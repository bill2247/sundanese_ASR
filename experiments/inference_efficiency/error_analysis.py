"""Inference-specific error analysis.

1. Long audio: test utterances are concatenated into ~30 s and ~60 s inputs (whole utterances separated by a
   short silence). Each input is decoded once, and its WER is compared with the WER of the same utterances decoded
   one by one, so the difference isolates the effect of input length.
2. Consistency: the same test utterances are decoded with batch size 1 and with a larger batch, and from the raw
   recording (full preprocessing) and from data/preprocessed/audio, to check that the inference path does not
   change the transcription.
3. Recordings (optional): WAV files recorded outside the corpus, e.g. with the demo microphone, scored against a
   ``references.csv`` with columns ``file,reference,condition``.

References and predictions are normalized and scored exactly like src.evaluation.evaluate.
"""

import argparse
import csv
import json
import sys
from pathlib import Path
from random import Random

import numpy as np

from src.evaluation.calculate_cer import character_stats
from src.evaluation.calculate_wer import ErrorStats, word_stats
from src.evaluation.evaluate import NORMALIZATION, reference_text
from src.inference.load_model import LoadedModel, add_model_arguments, load_model
from src.inference.transcribe import prepare_audio, transcribe_signals
from src.models.model_config import SAMPLE_RATE
from src.preprocessing.audio_loader import AudioLoadError, load_audio, load_wav
from src.tokenizer.normalize_transcript import normalize_transcript
from src.training.save_checkpoint import save_json


def read_rows(manifest: Path, split: str) -> list[dict]:
    with manifest.open(encoding="utf-8-sig", newline="") as stream:
        rows = [row for row in csv.DictReader(stream) if row["split"] == split]
    if not rows:
        raise ValueError(f"{manifest}: split {split!r} has no records")
    return rows


def hypothesis(text: str) -> str:
    return normalize_transcript(text, NORMALIZATION)


def score(pairs: list[tuple[str, str]]) -> dict:
    words, chars = ErrorStats(), ErrorStats()
    for reference, prediction in pairs:
        words.merge(word_stats(reference, prediction))
        chars.merge(character_stats(reference, prediction))
    return {"wer": words.rate, "cer": chars.rate, "words": words.to_dict(), "characters": chars.to_dict()}


def decode(loaded: LoadedModel, signals: list[np.ndarray], batch_size: int = 1) -> list[str]:
    texts = []
    for start in range(0, len(signals), batch_size):
        texts.extend(transcribe_signals(loaded, signals[start:start + batch_size]))
    return texts


def load_utterances(rows: list[dict], manifest: Path) -> list[dict]:
    utterances = []
    for row in rows:
        audio = load_wav(manifest.parent / row["processed_audio_path"], row["record_id"])
        signal = prepare_audio(audio.waveform, audio.sample_rate, preprocess=False)
        utterances.append({"record_id": row["record_id"], "signal": signal, "reference": reference_text(row)})
    return utterances


def long_audio(loaded: LoadedModel, utterances: list[dict], targets: list[float], count: int, gap: float,
               seed: int) -> dict:
    random = Random(seed)
    silence = np.zeros(int(gap * SAMPLE_RATE), dtype=np.float32)
    single_cache: dict[str, str] = {}
    samples = []
    for target in targets:
        for index in range(count):
            order = random.sample(range(len(utterances)), len(utterances))
            pieces, total = [], 0.0
            for position in order:
                pieces.append(utterances[position])
                total += len(utterances[position]["signal"]) / SAMPLE_RATE + gap
                if total >= target:
                    break
            signal = np.concatenate([part for piece in pieces for part in (piece["signal"], silence)][:-1])
            long_text = hypothesis(decode(loaded, [signal])[0])
            for piece in pieces:
                if piece["record_id"] not in single_cache:
                    single_cache[piece["record_id"]] = hypothesis(decode(loaded, [piece["signal"]])[0])
            reference = " ".join(piece["reference"] for piece in pieces)
            single_text = " ".join(single_cache[piece["record_id"]] for piece in pieces)
            samples.append({
                "target_seconds": target,
                "sample": index,
                "duration_seconds": round(len(signal) / SAMPLE_RATE, 3),
                "utterances": len(pieces),
                "record_ids": [piece["record_id"] for piece in pieces],
                "reference": reference,
                "long_prediction": long_text,
                "single_prediction": single_text,
                "long": score([(reference, long_text)]),
                "single": score([(reference, single_text)]),
            })
            print(f"  long audio {target:g} s #{index}: {samples[-1]['duration_seconds']:.1f} s", flush=True)
    summary = []
    for target in targets:
        group = [s for s in samples if s["target_seconds"] == target]
        summary.append({
            "target_seconds": target,
            "samples": len(group),
            "mean_duration_seconds": sum(s["duration_seconds"] for s in group) / len(group),
            "utterances": sum(s["utterances"] for s in group),
            "long": score([(s["reference"], s["long_prediction"]) for s in group]),
            "single": score([(s["reference"], s["single_prediction"]) for s in group]),
        })
    return {"gap_seconds": gap, "summary": summary, "samples": samples}


def consistency(loaded: LoadedModel, rows: list[dict], utterances: list[dict], batch_size: int,
                raw_manifest: Path, data_root: Path) -> dict:
    references = [u["reference"] for u in utterances]
    signals = [u["signal"] for u in utterances]
    single = [hypothesis(text) for text in decode(loaded, signals, 1)]
    batched = [hypothesis(text) for text in decode(loaded, signals, batch_size)]
    with raw_manifest.open(encoding="utf-8-sig", newline="") as stream:
        raw_paths = {row["record_id"]: row["audio_path"] for row in csv.DictReader(stream)}
    raw_signals = []
    for row in rows:
        audio = load_audio(raw_paths[row["record_id"]], data_root, row["record_id"])
        raw_signals.append(prepare_audio(audio.waveform, audio.sample_rate, preprocess=True))
    raw = [hypothesis(text) for text in decode(loaded, raw_signals, 1)]

    def compare(name: str, other: list[str]) -> dict:
        changed = [i for i, (a, b) in enumerate(zip(single, other)) if a != b]
        return {
            "condition": name,
            "utterances": len(single),
            "identical": len(single) - len(changed),
            "score": score(list(zip(references, other))),
            "examples": [{"record_id": utterances[i]["record_id"], "reference": references[i],
                          "baseline": single[i], "prediction": other[i]} for i in changed[:5]],
        }

    return {
        "baseline": {"condition": "preprocessed audio, batch size 1", "score": score(list(zip(references, single)))},
        "comparisons": [compare(f"preprocessed audio, batch size {batch_size}", batched),
                        compare("raw audio with full preprocessing, batch size 1", raw)],
    }


def recordings(loaded: LoadedModel, directory: Path) -> dict:
    table = directory / "references.csv"
    if not table.is_file():
        raise FileNotFoundError(f"{table}: expected columns file,reference,condition")
    with table.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    items = []
    for row in rows:
        item = {"file": row["file"], "condition": row.get("condition") or "unspecified",
                "reference": normalize_transcript(row["reference"], NORMALIZATION)}
        try:
            audio = load_wav(directory / row["file"])
            signal = prepare_audio(audio.waveform, audio.sample_rate, preprocess=True)
            item["duration_seconds"] = round(len(signal) / SAMPLE_RATE, 3)
            item["prediction"] = hypothesis(decode(loaded, [signal])[0])
            item["score"] = score([(item["reference"], item["prediction"])])
        except (AudioLoadError, ValueError) as error:
            item["error"] = str(error)
        items.append(item)
    conditions = sorted({item["condition"] for item in items})
    summary = [{"condition": condition, "files": len(group),
                "score": score([(i["reference"], i["prediction"]) for i in group])}
               for condition in conditions
               if (group := [i for i in items if i["condition"] == condition and "prediction" in i])]
    return {"directory": directory.as_posix(), "summary": summary, "files": items}


def pct(value) -> str:
    return "n/a" if value is None else f"{value * 100:.1f}%"


def table(headers: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    return "\n".join(lines + ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows])


def render(results: dict) -> str:
    parts = ["# Error analysis inference", "", f"Checkpoint `{results['model']['checkpoint']}`, "
             f"normalisasi `{NORMALIZATION}`, decoding {results['model']['decoding']}.", ""]
    if results.get("long_audio"):
        data = results["long_audio"]
        parts += ["## Audio panjang", "",
                  f"Ujaran test digabung dengan jeda {data['gap_seconds']:g} detik. WER gabungan dibandingkan "
                  "dengan WER ujaran yang sama bila ditranskripsi satu per satu.", "",
                  table(["Target", "Sampel", "Rerata durasi (s)", "Ujaran", "WER gabungan", "WER per ujaran",
                         "CER gabungan", "CER per ujaran"],
                        [[f"{g['target_seconds']:g} s", g["samples"], f"{g['mean_duration_seconds']:.1f}",
                          g["utterances"], pct(g["long"]["wer"]), pct(g["single"]["wer"]),
                          pct(g["long"]["cer"]), pct(g["single"]["cer"])] for g in data["summary"]])]
        worst = max(data["samples"], key=lambda s: (s["long"]["wer"] or 0) - (s["single"]["wer"] or 0))
        parts += ["", f"Contoh dengan selisih WER terbesar ({worst['target_seconds']:g} s #{worst['sample']}), "
                  "300 karakter pertama:", "", "```text",
                  "REF   : " + worst["reference"][:300], "LONG  : " + worst["long_prediction"][:300],
                  "SINGLE: " + worst["single_prediction"][:300], "```"]
    if results.get("consistency"):
        data = results["consistency"]
        base = data["baseline"]
        rows = [[base["condition"], "-", "-", pct(base["score"]["wer"]), pct(base["score"]["cer"])]]
        rows += [[c["condition"], c["utterances"], c["identical"], pct(c["score"]["wer"]), pct(c["score"]["cer"])]
                 for c in data["comparisons"]]
        parts += ["", "## Konsistensi jalur inference", "",
                  table(["Kondisi", "Ujaran", "Teks identik dengan baseline", "WER", "CER"], rows)]
    if results.get("recordings"):
        data = results["recordings"]
        parts += ["", "## Rekaman di luar korpus", "",
                  table(["Kondisi", "Berkas", "WER", "CER"],
                        [[g["condition"], g["files"], pct(g["score"]["wer"]), pct(g["score"]["cer"])]
                         for g in data["summary"]]), "",
                  table(["Berkas", "Kondisi", "Referensi", "Prediksi", "WER"],
                        [[i["file"], i["condition"], i["reference"], i.get("prediction", i.get("error", "")),
                          pct(i["score"]["wer"]) if "score" in i else "error"] for i in data["files"]])]
    return "\n".join(parts) + "\n"


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Inference-specific error analysis")
    add_model_arguments(parser)
    parser.add_argument("--manifest", type=Path, default=Path("data/preprocessed/preprocessed_manifest.csv"))
    parser.add_argument("--raw-manifest", type=Path, default=Path("data/splits/manifest.csv"))
    parser.add_argument("--data-root", type=Path, default=Path("."), help="root for raw audio paths")
    parser.add_argument("--split", default="test")
    parser.add_argument("--output", type=Path, default=Path("experiments/inference_efficiency/error_analysis"))
    parser.add_argument("--long-targets", type=float, nargs="*", default=[30.0, 60.0], metavar="SECONDS")
    parser.add_argument("--long-count", type=int, default=5)
    parser.add_argument("--gap", type=float, default=0.3, help="silence between joined utterances (seconds)")
    parser.add_argument("--consistency-subset", type=int, default=40, help="0 skips the consistency check")
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--recordings", type=Path, help="folder with WAV files and references.csv")
    parser.add_argument("--seed", type=int, default=42)
    return parser


def run(options) -> dict:
    if options.output.exists() and any(options.output.iterdir()):
        raise ValueError(f"{options.output}: choose an empty output directory")
    loaded = load_model(options.checkpoint, options.device, options.decoder)
    rows = read_rows(options.manifest, options.split)
    results = {"model": loaded.info(), "normalization": NORMALIZATION, "seed": options.seed}
    if options.long_targets and options.long_count > 0:
        print("long audio", flush=True)
        results["long_audio"] = long_audio(loaded, load_utterances(rows, options.manifest), options.long_targets,
                                           options.long_count, options.gap, options.seed)
    if options.consistency_subset > 0:
        subset = Random(options.seed).sample(rows, min(options.consistency_subset, len(rows)))
        print(f"consistency on {len(subset)} utterances", flush=True)
        results["consistency"] = consistency(loaded, subset, load_utterances(subset, options.manifest),
                                             options.batch_size, options.raw_manifest, options.data_root)
    if options.recordings is not None:
        print("recordings", flush=True)
        results["recordings"] = recordings(loaded, options.recordings)
    options.output.mkdir(parents=True, exist_ok=True)
    save_json(options.output / "results.json", results)
    (options.output / "summary.md").write_text(render(results), encoding="utf-8")
    return results


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = make_parser()
    options = parser.parse_args()
    try:
        results = run(options)
    except (AudioLoadError, ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")
    print(render(results))


if __name__ == "__main__":
    main()
