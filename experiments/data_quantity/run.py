"""Prepare and optionally run E4 training-data quantity experiments.

Prepare reproducible nested, speaker/source-stratified training subsets while
keeping validation/test unchanged:

    python -m experiments.data_quantity.run

Run all three fine-tuning/evaluation conditions when the local training stack
and pretrained checkpoint are available:

    python -m experiments.data_quantity.run --execute

Model downloads are disabled by default. Use --allow-model-download only when
the checkpoint is not cached and remote access is intended.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import importlib.util
import json
import math
import os
import random
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


EXPERIMENT = "E4: training data quantity"
DEFAULT_SEED = 42
DEFAULT_FRACTIONS = (0.25, 0.50, 1.00)
FIXED_SPLITS = ("validation", "test")
TRAIN_COLUMNS = (
    "record_id", "split", "source_id", "speaker_id", "processed_audio_path",
    "sample_rate", "duration_seconds", "transcript_raw", "transcript_normalized",
)


def read_manifest(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    required = set(TRAIN_COLUMNS)
    missing = sorted(required - set(fields))
    if missing:
        raise ValueError(f"{path}: missing required fields: {', '.join(missing)}")
    ids = [row["record_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError(f"{path}: record_id must be unique")
    invalid = [row["record_id"] for row in rows if row["split"] not in ("train", *FIXED_SPLITS)]
    if invalid:
        raise ValueError(f"{path}: unknown split labels, examples: {invalid[:5]}")
    return fields, rows


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def nested_stratified_order(rows: list[dict[str, str]], seed: int) -> list[dict[str, str]]:
    """Interleave shuffled speaker records in proportion to each speaker size."""
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["speaker_id"]].append(row)
    if not grouped:
        raise ValueError("Training split is empty")
    if any(not row["speaker_id"] or not row["source_id"] for row in rows):
        raise ValueError("Every training row needs source_id and speaker_id")

    speakers = sorted(grouped)
    for speaker in speakers:
        speaker_seed = int(sha256_text(f"{seed}:{speaker}")[:16], 16)
        random.Random(speaker_seed).shuffle(grouped[speaker])
    total = len(rows)
    selected_counts = Counter()
    order = []
    # A seeded tie break makes the stream reproducible. Every fraction is a
    # prefix of this one stream, so 25% is nested in 50%, which is nested in 100%.
    rng = random.Random(seed)
    tie_order = {speaker: rng.random() for speaker in speakers}
    positions = Counter()
    for step in range(total):
        candidates = [speaker for speaker in speakers if positions[speaker] < len(grouped[speaker])]
        speaker = max(
            candidates,
            key=lambda item: (((step + 1) * len(grouped[item]) / total) - selected_counts[item], tie_order[item], item),
        )
        order.append(grouped[speaker][positions[speaker]])
        positions[speaker] += 1
        selected_counts[speaker] += 1
    return order


def target_size(total: int, fraction: float) -> int:
    return min(total, max(1, math.floor(total * fraction + 0.5)))


def relative_audio_path(row: dict[str, str], input_manifest: Path, output_manifest: Path, repository_root: Path) -> str:
    audio_path = Path(row["processed_audio_path"])
    if not audio_path.is_absolute():
        audio_path = input_manifest.parent / audio_path
    audio_path = audio_path.resolve()
    try:
        audio_path.relative_to(repository_root)
    except ValueError as error:
        raise ValueError(f"Audio path lies outside repository: {audio_path}") from error
    return Path(os.path.relpath(audio_path, output_manifest.parent.resolve())).as_posix()


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def distribution(rows: list[dict[str, str]]) -> dict[str, Any]:
    counts: dict[str, Counter] = {"source": Counter(), "speaker": Counter()}
    for row in rows:
        counts["source"][row["source_id"]] += 1
        counts["speaker"][row["speaker_id"]] += 1
    return {
        "records": len(rows),
        "sources": dict(sorted(counts["source"].items())),
        "speakers": dict(sorted(counts["speaker"].items())),
    }


def prepare_experiment(
    repository_root: Path,
    input_manifest: Path,
    output_dir: Path,
    seed: int,
    fractions: tuple[float, ...] = DEFAULT_FRACTIONS,
) -> dict[str, Any]:
    fields, rows = read_manifest(input_manifest)
    train_rows = [row for row in rows if row["split"] == "train"]
    validation_rows = [row for row in rows if row["split"] == "validation"]
    test_rows = [row for row in rows if row["split"] == "test"]
    if not validation_rows or not test_rows:
        raise ValueError("Validation and test splits must be non-empty and remain fixed")

    train_order = nested_stratified_order(train_rows, seed)
    output_dir.mkdir(parents=True, exist_ok=True)
    cases = []
    previous_ids: set[str] = set()
    max_fraction_size = max(target_size(len(train_order), fraction) for fraction in fractions)
    for fraction in fractions:
        subset_size = target_size(len(train_order), fraction)
        subset = train_order[:subset_size]
        selected_ids = {row["record_id"] for row in subset}
        if not previous_ids.issubset(selected_ids):
            raise AssertionError("Nested training subset property was violated")
        previous_ids = selected_ids
        name = f"train_{int(fraction * 100):03d}pct.csv"
        manifest_path = output_dir / name
        copied_rows = []
        for row in [*subset, *validation_rows, *test_rows]:
            copied = {field: row.get(field, "") for field in fields}
            copied["processed_audio_path"] = relative_audio_path(row, input_manifest, manifest_path, repository_root)
            copied_rows.append(copied)
        write_csv(manifest_path, fields, copied_rows)
        train_distribution = distribution(subset)
        cases.append({
            "fraction": fraction,
            "label": f"{int(fraction * 100)}%",
            "manifest": manifest_path.relative_to(repository_root).as_posix(),
            "manifest_sha256": sha256_file(manifest_path),
            "training": train_distribution,
            "validation_records": len(validation_rows),
            "validation_record_ids_sha256": sha256_text("\n".join(sorted(row["record_id"] for row in validation_rows))),
            "test_records": len(test_rows),
            "test_record_ids_sha256": sha256_text("\n".join(sorted(row["record_id"] for row in test_rows))),
            "selected_record_ids_sha256": sha256_text("\n".join(sorted(selected_ids))),
            "status": "prepared",
            "wer": None,
            "cer": None,
        })

    config = {
        "experiment": EXPERIMENT,
        "seed": seed,
        "fractions": list(fractions),
        "selection": "nested deterministic speaker-stratified stream, proportional to speaker record counts; source balance follows source-scoped speaker membership",
        "model": "facebook/mms-300m",
        "model_revision": "resolved by src/models/model_config.py and recorded in each run.json",
        "epochs": 5,
        "batch_size": 2,
        "gradient_accumulation": 4,
        "learning_rate": 3e-5,
        "feature_encoder": "frozen",
        "validation_test_fixed": True,
        "input_manifest": input_manifest.relative_to(repository_root).as_posix(),
        "input_manifest_sha256": sha256_file(input_manifest),
        "input_training_records": len(train_rows),
        "fixed_validation_records": len(validation_rows),
        "fixed_test_records": len(test_rows),
        "largest_subset_records": max_fraction_size,
        "cases": cases,
    }
    (output_dir / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return config


def write_data_quantity_svg(path: Path, cases: list[dict[str, Any]]) -> None:
    width, height = 920, 480
    left, top, chart_width, chart_height = 105, 60, 730, 320
    maximum = max(
        case["training"]["records"] + case["validation_records"] + case["test_records"]
        for case in cases
    ) * 1.12
    colors = {"train": "#3056D3", "validation": "#27A99A", "test": "#F4A340"}
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="460" y="30" text-anchor="middle" font-family="Arial" font-size="20" font-weight="bold">E4: Ukuran Data Training dan Holdout Tetap</text>',
    ]
    for tick in range(0, 6):
        value = maximum * tick / 5
        y = top + chart_height - chart_height * value / maximum
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + chart_width}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        parts.append(f'<text x="{left - 12}" y="{y + 4:.1f}" text-anchor="end" font-family="Arial" font-size="12" fill="#4b5563">{value:.0f}</text>')
    parts.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + chart_height}" stroke="#374151"/>')
    parts.append(f'<line x1="{left}" y1="{top + chart_height}" x2="{left + chart_width}" y2="{top + chart_height}" stroke="#374151"/>')
    parts.append(f'<text x="25" y="{top + chart_height / 2}" transform="rotate(-90 25 {top + chart_height / 2})" text-anchor="middle" font-family="Arial" font-size="13">Jumlah rekaman</text>')
    slot = chart_width / len(cases)
    bar_width = 120
    for index, case in enumerate(cases):
        x = left + slot * index + (slot - bar_width) / 2
        y_bottom = top + chart_height
        segments = [
            ("train", case["training"]["records"]),
            ("validation", case["validation_records"]),
            ("test", case["test_records"]),
        ]
        for label, count in segments:
            bar_height = chart_height * count / maximum
            y = y_bottom - bar_height
            parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_width}" height="{bar_height:.1f}" fill="{colors[label]}"/>')
            parts.append(f'<text x="{x + bar_width / 2:.1f}" y="{y + bar_height / 2 + 4:.1f}" text-anchor="middle" font-family="Arial" font-size="12" fill="#ffffff">{count}</text>')
            y_bottom = y
        parts.append(f'<text x="{x + bar_width / 2:.1f}" y="{top + chart_height + 25}" text-anchor="middle" font-family="Arial" font-size="14">{html.escape(case["label"])}</text>')
    legend_x = left + 120
    for label, offset in (("train", 0), ("validation", 160), ("test", 340)):
        x = legend_x + offset
        parts.append(f'<rect x="{x}" y="420" width="16" height="16" fill="{colors[label]}"/>')
        parts.append(f'<text x="{x + 23}" y="433" font-family="Arial" font-size="13">{label}</text>')
    parts.append('<text x="460" y="465" text-anchor="middle" font-family="Arial" font-size="12" fill="#4b5563">Ukuran validation dan test sama pada semua kondisi.</text>')
    parts.append('</svg>')
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def write_metrics_svg(path: Path, cases: list[dict[str, Any]]) -> None:
    completed = [case for case in cases if case.get("wer") is not None and case.get("cer") is not None]
    width, height = 920, 440
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="460" y="34" text-anchor="middle" font-family="Arial" font-size="20" font-weight="bold">E4: WER/CER pada Test Set Tetap</text>',
    ]
    if not completed:
        parts.extend([
            '<rect x="75" y="90" width="770" height="260" rx="16" fill="#f3f4f6" stroke="#d1d5db"/>',
            '<text x="460" y="195" text-anchor="middle" font-family="Arial" font-size="24" fill="#374151">WER/CER belum tersedia</text>',
            '<text x="460" y="235" text-anchor="middle" font-family="Arial" font-size="15" fill="#4b5563">Jalankan ketiga kondisi fine-tuning untuk mengisi grafik ini.</text>',
            '<text x="460" y="265" text-anchor="middle" font-family="Arial" font-size="13" fill="#6b7280">Tidak ada metrik yang disimulasikan atau diisi dengan nilai placeholder.</text>',
        ])
    else:
        left, top, chart_width, chart_height = 100, 75, 720, 270
        values = [float(case[key]) * 100 for case in completed for key in ("wer", "cer")]
        maximum = max(100.0, math.ceil(max(values) / 10) * 10)
        for tick in range(0, 6):
            value = maximum * tick / 5
            y = top + chart_height - chart_height * value / maximum
            parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{left + chart_width}" y2="{y:.1f}" stroke="#e5e7eb"/>')
            parts.append(f'<text x="{left - 10}" y="{y + 4:.1f}" text-anchor="end" font-family="Arial" font-size="12">{value:.0f}%</text>')
        colors = {"wer": "#3056D3", "cer": "#E17836"}
        slot = chart_width / len(completed)
        for index, case in enumerate(completed):
            center = left + slot * index + slot / 2
            for metric, dx in (("wer", -18), ("cer", 18)):
                value = float(case[metric]) * 100
                y = top + chart_height - chart_height * value / maximum
                parts.append(f'<circle cx="{center + dx:.1f}" cy="{y:.1f}" r="7" fill="{colors[metric]}"/>')
                parts.append(f'<text x="{center + dx:.1f}" y="{y - 12:.1f}" text-anchor="middle" font-family="Arial" font-size="11">{value:.1f}%</text>')
            parts.append(f'<text x="{center:.1f}" y="{top + chart_height + 25}" text-anchor="middle" font-family="Arial" font-size="14">{html.escape(case["label"])}</text>')
        for label, x, color in (("WER", 350, colors["wer"]), ("CER", 470, colors["cer"])):
            parts.append(f'<circle cx="{x}" cy="390" r="6" fill="{color}"/><text x="{x + 14}" y="395" font-family="Arial" font-size="13">{label}</text>')
    parts.append('</svg>')
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def render_summary(config: dict[str, Any], results: dict[str, Any], environment: dict[str, Any]) -> str:
    cases = results["cases"]
    lines = [
        "# E4 — Training Data Quantity",
        "",
        "## Tujuan dan protokol",
        "",
        "Menguji pengaruh jumlah data training terhadap performa ASR dengan membandingkan subset 25%, 50%, dan 100%. Validation dan test memakai record yang sama di semua kondisi. Setiap subset training dipilih secara reproducible, bertingkat (subset kecil termasuk dalam subset lebih besar), dan menjaga representasi speaker serta sumber secara proporsional.",
        "",
        f"- Seed subset dan training: `{config['seed']}`.",
        f"- Model: `{config['model']}` ({config['model_revision']}).",
        f"- Parameter tetap: {config['epochs']} epoch, batch size {config['batch_size']}, gradient accumulation {config['gradient_accumulation']}, learning rate `{config['learning_rate']}`, feature encoder `{config['feature_encoder']}`.",
        f"- Training penuh tersedia: {config['input_training_records']} record; validation tetap {config['fixed_validation_records']}; test tetap {config['fixed_test_records']}.",
        "",
        "## Hasil",
        "",
        "| Kondisi | Train | Validation tetap | Test tetap | WER test | CER test | Status |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for case in cases:
        wer = "Belum tersedia" if case.get("wer") is None else f"{100 * case['wer']:.2f}%"
        cer = "Belum tersedia" if case.get("cer") is None else f"{100 * case['cer']:.2f}%"
        lines.append(f"| {case['label']} | {case['training']['records']} | {case['validation_records']} | {case['test_records']} | {wer} | {cer} | {case['status']} |")
    lines.extend([
        "",
        "### Distribusi subset training",
        "",
        "| Kondisi | Record per sumber | Jumlah speaker | Record per speaker (min–max) |",
        "| --- | --- | ---: | ---: |",
    ])
    for case in cases:
        speaker_counts = list(case["training"]["speakers"].values())
        per_source = ", ".join(f"{source}: {count}" for source, count in case["training"]["sources"].items())
        lines.append(f"| {case['label']} | {per_source} | {len(speaker_counts)} | {min(speaker_counts)}–{max(speaker_counts)} |")
    lines.extend(["", "![Jumlah record per kondisi; validation dan test tetap](data_quantity.svg)", "", "![WER/CER test](wer_cer.svg)", ""])
    if results.get("execution_status") == "blocked_missing_dependencies":
        missing = ", ".join(f"`{name}`" for name in environment.get("missing_dependencies", []))
        lines.extend([
            "## Status eksekusi model",
            "",
            f"Subset dan artefak eksperimen sudah dibuat, tetapi training belum dapat dijalankan karena interpreter `{environment['python_executable']}` tidak memiliki dependensi berikut: {missing}.",
            "WER/CER sengaja dibiarkan kosong; grafik tidak mengarang hasil. Pasang dependensi pada `requirements-fine-tuning.txt`, siapkan checkpoint model secara lokal, lalu jalankan `python -m experiments.data_quantity.run --execute`.",
            "",
        ])
    elif results.get("execution_status") == "prepared_only":
        lines.extend(["## Status eksekusi model", "", "Artefak subset telah disiapkan. Fine-tuning belum diminta (`--execute` belum digunakan), sehingga WER/CER belum tersedia.", ""])
    elif results.get("execution_status") == "completed":
        lines.extend(["## Status eksekusi model", "", "Ketiga kondisi berhasil dilatih dan dievaluasi pada test set tetap.", ""])
    elif results.get("execution_status") == "failed":
        lines.extend(["## Status eksekusi model", "", f"Eksperimen berhenti pada `{results.get('failed_case')}`. Periksa log pada direktori `runs/` sebelum menafsirkan metrik.", ""])
    lines.extend([
        "## Artefak dan reproduksibilitas",
        "",
        "- `config.json`: seed, rasio, parameter training, ukuran subset, checksum manifest, dan ID subset.",
        "- `train_025pct.csv`, `train_050pct.csv`, `train_100pct.csv`: manifest per kondisi dengan validation/test tetap.",
        "- `results.json`: status, metrik, dan distribusi tiap kondisi.",
        "- `data_quantity.svg` dan `wer_cer.svg`: diagram jumlah data dan plot metrik.",
        "- Direktori `runs/`: log training, history, test predictions, dan checkpoint jika training berhasil.",
        "",
        "WER/CER dihitung dari test split yang sama. Selain ukuran train, model, tokenizer, seed training, optimizer, jumlah epoch, batch size, learning rate, encoder strategy, validation set, dan decoding dijaga tetap.",
        "",
    ])
    return "\n".join(lines)


def write_artifacts(output_dir: Path, config: dict[str, Any], results: dict[str, Any], environment: dict[str, Any]) -> None:
    results_path = output_dir / "results.json"
    results_path.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_data_quantity_svg(output_dir / "data_quantity.svg", results["cases"])
    write_metrics_svg(output_dir / "wer_cer.svg", results["cases"])
    (output_dir / "summary.md").write_text(render_summary(config, results, environment), encoding="utf-8")


def metric_value(metrics: dict[str, Any], name: str) -> float | None:
    value = metrics.get(name)
    if isinstance(value, dict):
        value = value.get("rate")
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def run_training(
    repository_root: Path,
    output_dir: Path,
    config: dict[str, Any],
    results: dict[str, Any],
    environment: dict[str, Any],
    allow_model_download: bool,
) -> None:
    missing = [name for name in ("torch", "transformers", "huggingface_hub") if importlib.util.find_spec(name) is None]
    environment["missing_dependencies"] = missing
    if missing:
        results["execution_status"] = "blocked_missing_dependencies"
        results["execution_message"] = "Required fine-tuning dependencies are not installed in the current interpreter."
        for case in results["cases"]:
            case["status"] = "blocked_missing_dependencies"
        return

    tokenizer = repository_root / "data/tokenizer"
    common_args = [
        "--tokenizer", str(tokenizer),
        "--model", config["model"],
        "--epochs", str(config["epochs"]),
        "--batch-size", str(config["batch_size"]),
        "--accumulation", str(config["gradient_accumulation"]),
        "--learning-rate", str(config["learning_rate"]),
        "--encoder", config["feature_encoder"],
        "--seed", str(config["seed"]),
        "--device", "auto",
    ]
    child_environment = os.environ.copy()
    if not allow_model_download:
        child_environment["HF_HUB_OFFLINE"] = "1"
        child_environment["TRANSFORMERS_OFFLINE"] = "1"
    results["execution_status"] = "running"
    for case in results["cases"]:
        case["status"] = "running"
        write_artifacts(output_dir, config, results, environment)
        run_dir = output_dir / "runs" / case["label"]
        run_dir.mkdir(parents=True, exist_ok=True)
        log_dir = output_dir / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_path = log_dir / f"{case['label'].replace('%', 'pct')}.log"
        # Older runner versions put experiment.log inside run_dir. Move that
        # lone file out so the training process sees an empty output directory.
        legacy_log = run_dir / "experiment.log"
        if legacy_log.is_file() and {item.name for item in run_dir.iterdir()} == {"experiment.log"}:
            legacy_log.replace(log_dir / f"{case['label'].replace('%', 'pct')}.previous.log")
        if log_path.exists():
            log_path.replace(log_dir / f"{case['label'].replace('%', 'pct')}.previous.log")
        manifest = repository_root / case["manifest"]
        train_command = [
            sys.executable, "-m", "src.training.train",
            "--manifest", str(manifest), "--output", str(run_dir), *common_args,
        ]
        test_command = [*train_command[:3], "--manifest", str(manifest), "--output", str(run_dir), *common_args, "--test"]
        try:
            with log_path.open("w", encoding="utf-8") as log:
                log.write("TRAIN: " + " ".join(train_command) + "\n")
                log.flush()
                training = subprocess.run(train_command, cwd=repository_root, env=child_environment, stdout=log, stderr=subprocess.STDOUT, check=False)
                if training.returncode != 0:
                    raise RuntimeError(f"training exited with status {training.returncode}")
                log.write("\nTEST: " + " ".join(test_command) + "\n")
                log.flush()
                evaluation = subprocess.run(test_command, cwd=repository_root, env=child_environment, stdout=log, stderr=subprocess.STDOUT, check=False)
                if evaluation.returncode != 0:
                    raise RuntimeError(f"test evaluation exited with status {evaluation.returncode}")
            test_path = run_dir / "test.json"
            metrics = json.loads(test_path.read_text(encoding="utf-8"))
            case["wer"] = metric_value(metrics, "wer")
            case["cer"] = metric_value(metrics, "cer")
            case["test_metrics"] = str(test_path.relative_to(repository_root))
            case["status"] = "completed" if case["wer"] is not None and case["cer"] is not None else "completed_without_metrics"
            case["training_history"] = str((run_dir / "history.json").relative_to(repository_root))
        except (OSError, RuntimeError, json.JSONDecodeError) as error:
            case["status"] = "failed"
            case["error"] = f"{type(error).__name__}: {error}"
            results["execution_status"] = "failed"
            results["failed_case"] = case["label"]
            break
        write_artifacts(output_dir, config, results, environment)
    if results["execution_status"] != "failed":
        results["execution_status"] = "completed" if all(case["status"] == "completed" for case in results["cases"]) else "failed"


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Prepare/run E4 data quantity experiments")
    parser.add_argument("--repository-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--manifest", type=Path, default=Path("data/preprocessed/preprocessed_manifest.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("experiments/data_quantity/artifacts"))
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--accumulation", type=int, default=4)
    parser.add_argument("--learning-rate", type=float, default=3e-5)
    parser.add_argument("--model", default="facebook/mms-300m")
    parser.add_argument("--encoder", choices=("frozen", "unfrozen"), default="frozen")
    parser.add_argument("--execute", action="store_true", help="train/evaluate each subset; otherwise only prepare artifacts")
    parser.add_argument("--allow-model-download", action="store_true", help="allow Transformers/Hugging Face to download the model")
    return parser


def main() -> None:
    parser = make_parser()
    options = parser.parse_args()
    if options.epochs < 1 or options.batch_size < 1 or options.accumulation < 1 or options.learning_rate <= 0:
        parser.error("epochs, batch-size, accumulation, and learning-rate must be positive")
    repository_root = options.repository_root.resolve()
    input_manifest = options.manifest if options.manifest.is_absolute() else repository_root / options.manifest
    output_dir = options.output_dir if options.output_dir.is_absolute() else repository_root / options.output_dir
    config = prepare_experiment(repository_root, input_manifest, output_dir, options.seed)
    config.update({
        "epochs": options.epochs,
        "batch_size": options.batch_size,
        "gradient_accumulation": options.accumulation,
        "learning_rate": options.learning_rate,
        "model": options.model,
        "feature_encoder": options.encoder,
    })
    (output_dir / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    environment = {
        "python_executable": sys.executable,
        "python_version": sys.version.split()[0],
        "missing_dependencies": [],
        "model_download_allowed": options.allow_model_download,
    }
    results = {
        "experiment": EXPERIMENT,
        "config": config,
        "cases": config["cases"],
        "execution_status": "prepared_only",
        "execution_message": "Training was not launched. Use --execute when compute and local model weights are available.",
    }
    if options.execute:
        run_training(repository_root, output_dir, config, results, environment, options.allow_model_download)
    (output_dir / "environment.json").write_text(json.dumps(environment, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_artifacts(output_dir, config, results, environment)
    print(f"Prepared E4 artifacts: {output_dir}")
    for case in results["cases"]:
        print(f"{case['label']}: train={case['training']['records']}, validation={case['validation_records']} fixed, test={case['test_records']} fixed, status={case['status']}")
    print(f"Execution status: {results['execution_status']}")


if __name__ == "__main__":
    main()
