"""Export model and evaluation inputs for downstream programs."""

from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from ..data.dataset_statistics import read_csv
from ..evaluation.evaluate import load_predictions
from ..inference.load_model import resolve_checkpoint


EVALUATION_FILES = ("metrics.json", "error_analysis.json", "per_utterance.csv",
                    "alignments.jsonl", "report.md")
CHECKPOINT_FILES = ("model.safetensors", "config.json", "preprocessor_config.json",
                    "vocab.json", "tokenizer_config.json")

EVALUATION_GUIDE = """# Evaluasi ASR

`predictions/test.json` berisi prediksi, referensi, dan ID rekaman uji.
`analysis/` memuat WER, CER, hasil per rekaman, serta alignment dan analisis kesalahan.
Untuk melakukan evaluasi ulang, ekstrak arsip ke direktori proyek dan jalankan modul ini dari sana.

```sh
python -m src.evaluation.evaluate \\
  --predictions asr-evaluation/predictions/test.json \\
  --manifest asr-evaluation/data/preprocessed_manifest.csv \\
  --metadata asr-evaluation/data/metadata.csv \\
  --audio-report asr-evaluation/data/audio_manifest.csv \\
  --output asr-evaluation/recomputed
```

Penghitungan ulang memakai prediksi yang sudah tersimpan dan dapat dijalankan tanpa GPU.
"""

INFERENCE_GUIDE = """# Inferensi ASR

`best/` memuat bobot, konfigurasi model, konfigurasi audio, dan tokenizer.
`data/test.csv` memuat manifest untuk WAV olahan di dalam arsip. Ekstrak arsip
ke direktori proyek, lalu gunakan demo atau API inferensi dari proyek.

```sh
python -m src.demo.app --checkpoint asr-inference/best \\
  --manifest asr-inference/data/test.csv --device auto
```

```python
from pathlib import Path
from src.inference.load_model import load_model
from src.inference.transcribe import transcribe_file

model = load_model(Path("asr-inference/best"), device="auto")
result = transcribe_file(model, Path("rekaman.wav"))
print(result.text)
```

Arsip dapat dipakai untuk inferensi segera setelah dependensi proyek terpasang.
Untuk benchmark yang memakai audio mentah, gunakan korpus sumber dan manifest mentah.
"""


MODEL_GUIDE = """# Checkpoint ASR

`best/` memuat bobot, konfigurasi model dan audio, serta tokenizer CTC.
`run.json` mencatat konfigurasi dan `history.json` mencatat setiap epoch.
`data/` memuat manifest, metadata, dan WAV uji olahan.

Ekstrak arsip ke direktori proyek. Untuk menghasilkan prediksi uji dan
menjalankan evaluasi, gunakan perintah berikut dari direktori proyek.

```sh
python -m src.training.train --test --manifest asr-model/data/test.csv \\
  --output asr-model --device auto
python -m src.evaluation.evaluate --predictions asr-model/test.json \\
  --manifest asr-model/data/preprocessed_manifest.csv \\
  --metadata asr-model/data/metadata.csv \\
  --audio-report asr-model/data/audio_manifest.csv --output asr-model/analysis
```

Untuk membuka demo, gunakan checkpoint yang sama.

```sh
python -m src.demo.app --checkpoint asr-model/best \\
  --manifest asr-model/data/test.csv --device auto
```
"""


def _inference_files(checkpoint: Path, manifest: Path, test_rows: list[dict]) -> dict[str, Path]:
    test_manifest = manifest.parent / "test.csv"
    _, exported_test = read_csv(test_manifest)
    if exported_test != test_rows:
        raise ValueError("Exported test.csv must contain exactly the manifest test rows")

    files = {
        "data/test.csv": test_manifest,
        **{f"best/{name}": checkpoint / name for name in CHECKPOINT_FILES},
    }
    for row in test_rows:
        relative = PurePosixPath(row["processed_audio_path"])
        if relative.is_absolute() or ".." in relative.parts or not relative.parts:
            raise ValueError(f"Invalid processed audio path: {relative}")
        files[f"data/{relative}"] = manifest.parent / relative
    return files


def _write_archive(path: Path, files: dict[str, Path], guide: str) -> None:
    missing = [source for source in files.values() if not source.is_file()]
    if missing:
        raise FileNotFoundError(missing[0])
    with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=3) as archive:
        for name, source in files.items():
            compression = ZIP_STORED if source.suffix == ".safetensors" else ZIP_DEFLATED
            archive.write(source, f"{path.stem}/{name}", compress_type=compression)
        archive.writestr(f"{path.stem}/README.md", guide)


def export_checkpoint(
    run: Path, manifest: Path, metadata: Path, output: Path, *, pilot_results: Path | None = None,
) -> Path:
    """Package the validation-selected checkpoint before test prediction."""
    _, rows = read_csv(manifest)
    test_rows = [row for row in rows if row["split"] == "test"]
    if not test_rows or len({row["record_id"] for row in test_rows}) != len(test_rows):
        raise ValueError("The manifest must contain unique test record IDs")
    files = {
        **_inference_files(resolve_checkpoint(run), manifest, test_rows),
        "data/preprocessed_manifest.csv": manifest,
        "data/metadata.csv": metadata,
        "data/audio_manifest.csv": manifest.parent / "audio_manifest.csv",
        "run.json": run / "run.json",
        "history.json": run / "history.json",
    }
    if pilot_results is not None:
        files["experiments/e2_e3.json"] = pilot_results

    output.mkdir(parents=True, exist_ok=True)
    target = output / "asr-model.zip"
    with TemporaryDirectory(dir=output) as temp:
        staging = Path(temp) / target.name
        _write_archive(staging, files, MODEL_GUIDE)
        staging.replace(target)
    return target


def export_zip(
    run: Path, manifest: Path, metadata: Path, analysis: Path, output: Path
) -> tuple[Path, Path]:
    """Package outputs from a run whose test predictions and report are complete."""
    checkpoint = resolve_checkpoint(run)
    _, rows = read_csv(manifest)
    test_rows = [row for row in rows if row["split"] == "test"]
    ids = {row["record_id"] for row in test_rows}
    predictions = run / "test.json"
    if not ids or len(ids) != len(test_rows) or set(load_predictions(predictions)) != ids:
        raise ValueError("Test predictions and manifest must contain the same unique record IDs")

    evaluation = {
        "data/preprocessed_manifest.csv": manifest,
        "data/metadata.csv": metadata,
        "data/audio_manifest.csv": manifest.parent / "audio_manifest.csv",
        "predictions/test.json": predictions,
        **{f"analysis/{name}": analysis / name for name in EVALUATION_FILES},
    }
    inference = _inference_files(checkpoint, manifest, test_rows)

    for name in ("run.json", "history.json"):
        evaluation[name] = inference[name] = run / name

    output.mkdir(parents=True, exist_ok=True)
    targets = output / "asr-evaluation.zip", output / "asr-inference.zip"
    with TemporaryDirectory(dir=output) as temp:
        for target, files, guide in zip(targets, (evaluation, inference), (EVALUATION_GUIDE, INFERENCE_GUIDE)):
            _write_archive(Path(temp) / target.name, files, guide)
        for target in targets:
            (Path(temp) / target.name).replace(target)
    return targets
