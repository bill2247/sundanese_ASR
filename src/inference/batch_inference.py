import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

from ..models.model_config import SAMPLE_RATE
from ..preprocessing.audio_loader import AudioLoadError, load_wav
from ..training.batches import SPLITS, read_manifest
from ..training.save_checkpoint import save_json
from .load_model import LoadedModel, add_model_arguments, load_model
from .transcribe import InferenceError, prepare_audio, transcribe_signals


CSV_FIELDS = ("record_id", "path", "prediction", "duration_seconds", "batch", "batch_seconds", "error")


@dataclass
class Item:
    record_id: str
    path: Path
    reference: str | None = None


def folder_items(directory: Path) -> list[Item]:
    if not directory.is_dir():
        raise FileNotFoundError(f"{directory}: input directory does not exist")
    paths = sorted(path for path in directory.rglob("*") if path.is_file() and path.suffix.lower() == ".wav")
    if not paths:
        raise ValueError(f"{directory}: no .wav files found")
    return [Item(path.relative_to(directory).as_posix(), path) for path in paths]


def manifest_items(manifest: Path, split: str) -> list[Item]:
    records = read_manifest(manifest)[split]
    if not records:
        raise ValueError(f"{manifest}: split {split!r} has no records")
    return [Item(record.record_id, record.path, record.text) for record in records]


def run_batches(loaded: LoadedModel, items: list[Item], batch_size: int, preprocess: bool) -> list[dict]:
    """Transcribe items in fixed-size groups; a failing file is reported and the rest continue."""
    rows = []
    for number, start in enumerate(range(0, len(items), batch_size)):
        group = items[start:start + batch_size]
        ready, signals = [], []
        for item in group:
            row = {"record_id": item.record_id, "path": item.path.as_posix(), "prediction": None,
                   "duration_seconds": None, "batch": number, "batch_seconds": None, "error": None}
            if item.reference is not None:
                row["reference"] = item.reference
            rows.append(row)
            try:
                audio = load_wav(item.path, item.record_id)
                began = perf_counter()
                signal = prepare_audio(audio.waveform, audio.sample_rate, preprocess)
                row["_prepare"] = perf_counter() - began
                row["duration_seconds"] = round(len(signal) / SAMPLE_RATE, 6)
                ready.append(row)
                signals.append(signal)
            except (AudioLoadError, InferenceError) as error:
                row["error"] = str(error)
        if not signals:
            continue
        began = perf_counter()
        try:
            texts = transcribe_signals(loaded, signals)
        except InferenceError as error:
            for row in ready:
                row["error"] = str(error)
            continue
        elapsed = perf_counter() - began + sum(row.pop("_prepare") for row in ready)
        for row, text in zip(ready, texts):
            row["prediction"] = text
            row["batch_seconds"] = round(elapsed, 6)
    for row in rows:
        row.pop("_prepare", None)
    return rows


def summarize(rows: list[dict], loaded: LoadedModel, batch_size: int, preprocess: bool) -> dict:
    done = [row for row in rows if row["error"] is None]
    audio = sum(row["duration_seconds"] for row in done)
    batches = {row["batch"]: row["batch_seconds"] for row in done}
    seconds = sum(batches.values())
    return {
        "files": len(rows),
        "transcribed": len(done),
        "failed": len(rows) - len(done),
        "audio_seconds": round(audio, 3),
        "inference_seconds": round(seconds, 3),
        "rtf": round(seconds / audio, 4) if audio else None,
        "batch_size": batch_size,
        "preprocess": preprocess,
        **loaded.info(),
    }


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Transcribe a folder of WAV files or a manifest split")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="folder of raw .wav files (searched recursively)")
    source.add_argument("--manifest", type=Path, help="preprocessed manifest, e.g. data/preprocessed/preprocessed_manifest.csv")
    parser.add_argument("--split", choices=SPLITS, default="test", help="manifest split to transcribe")
    parser.add_argument("--output", type=Path, required=True,
                        help=".json (evaluate.py format, manifest mode) or .csv")
    add_model_arguments(parser)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--limit", type=int, help="only the first N files (quick check)")
    parser.add_argument("--no-preprocess", action="store_true",
                        help="folder input is already preprocessed 16 kHz mono audio")
    options = parser.parse_args()
    try:
        if options.batch_size < 1 or (options.limit is not None and options.limit < 1):
            raise ValueError("--batch-size and --limit must be positive")
        if options.output.suffix.lower() not in (".json", ".csv"):
            raise ValueError(f"{options.output}: output must end in .json or .csv")
        # Manifest audio comes from data/preprocessed/audio and is fed as-is, exactly like src.training.
        preprocess = options.input is not None and not options.no_preprocess
        items = (folder_items(options.input) if options.input is not None
                 else manifest_items(options.manifest, options.split))[:options.limit]
        loaded = load_model(options.checkpoint, options.device, options.decoder)
        rows = run_batches(loaded, items, options.batch_size, preprocess)
        summary = summarize(rows, loaded, options.batch_size, preprocess)
        if options.manifest is not None:
            summary.update(manifest=options.manifest.as_posix(), split=options.split)
        options.output.parent.mkdir(parents=True, exist_ok=True)
        if options.output.suffix.lower() == ".csv":
            write_csv(options.output, rows)
        else:
            save_json(options.output, {**summary, "records": len(rows), "predictions": rows})
    except (AudioLoadError, ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(summary, ensure_ascii=False), flush=True)
    for row in rows:
        if row["error"]:
            print(f"failed: {row['record_id']}: {row['error']}", flush=True)


if __name__ == "__main__":
    main()
