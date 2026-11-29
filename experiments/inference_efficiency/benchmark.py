"""E6: inference time, throughput, and real-time factor (RTF) of the fine-tuned wav2vec 2.0 model.

Timed section = preprocessing + forward pass + greedy decoding (the ``inference_seconds`` of
src.inference). Reading files from disk and loading the model are excluded; model loading is timed
separately. Raw test-split audio is used so the preprocessing cost matches real use.

The transcriptions produced while timing are also scored (WER/CER per duration group, normalized and
scored like src.evaluation.evaluate), so speed and accuracy come from the same run.
"""

import argparse
import csv
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from random import Random
from statistics import mean, median, stdev
from time import perf_counter

import numpy as np
import torch

from src.evaluation.calculate_cer import character_stats
from src.evaluation.calculate_wer import ErrorStats, word_stats
from src.evaluation.classify_errors import DURATION_BINS, duration_bucket
from src.evaluation.evaluate import NORMALIZATION, reference_text
from src.inference.load_model import LoadedModel, add_model_arguments, load_model
from src.inference.transcribe import prepare_audio, transcribe_signals
from src.models.model_config import SAMPLE_RATE
from src.preprocessing.audio_loader import AudioLoadError, load_audio
from src.tokenizer.normalize_transcript import normalize_transcript
from src.training.batches import SPLITS
from src.training.save_checkpoint import save_json


BUCKETS = [label for _, _, label in DURATION_BINS]


def processor_name() -> str:
    if platform.system() == "Windows":
        import winreg
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        except OSError:
            pass
    return platform.processor() or platform.machine()


def environment(loaded: LoadedModel) -> dict:
    return {
        "processor": processor_name(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "torch": torch.__version__,
        "torch_threads": torch.get_num_threads(),
        "device": str(loaded.device),
        "cuda_device": torch.cuda.get_device_name(loaded.device) if loaded.device.type == "cuda" else None,
    }


def read_audio(
    manifest: Path, raw_manifest: Path, split: str, limit: int | None, data_root: Path = Path(".")
) -> list[dict]:
    """Test-split records from the preprocessed manifest, loaded from their raw source files."""
    with manifest.open(encoding="utf-8-sig", newline="") as stream:
        rows = [row for row in csv.DictReader(stream) if row["split"] == split]
    with raw_manifest.open(encoding="utf-8-sig", newline="") as stream:
        raw_paths = {row["record_id"]: row["audio_path"] for row in csv.DictReader(stream)}
    missing = [row["record_id"] for row in rows if row["record_id"] not in raw_paths]
    if missing:
        raise ValueError(f"{raw_manifest}: no raw audio path for {len(missing)} records, e.g. {missing[:3]}")
    records = []
    for row in rows[:limit]:
        record_id = row["record_id"]
        audio = load_audio(raw_paths[record_id], data_root, record_id)
        records.append({"record_id": record_id, "waveform": audio.waveform, "sample_rate": audio.sample_rate,
                        "duration_seconds": audio.duration_seconds, "synthetic": False,
                        "reference": reference_text(row)})
    if not records:
        raise ValueError(f"{manifest}: split {split!r} has no records")
    return records


def synthetic_records(records: list[dict], targets: list[float], count: int, seed: int) -> list[dict]:
    """Long inputs built by concatenating 16 kHz test utterances; for timing only."""
    prepared = [prepare_audio(r["waveform"], r["sample_rate"]) for r in records]
    random = Random(seed)
    made = []
    for target in targets:
        for index in range(count):
            pieces, total = [], 0
            while total < target * SAMPLE_RATE:  # reuse utterances when the pool is shorter than the target
                position = random.randrange(len(prepared))
                pieces.append(prepared[position])
                total += len(prepared[position])
            signal = np.concatenate(pieces)[: int(target * SAMPLE_RATE)]
            made.append({"record_id": f"synthetic-{target:g}s-{index}", "waveform": signal,
                         "sample_rate": SAMPLE_RATE, "duration_seconds": len(signal) / SAMPLE_RATE,
                         "synthetic": True, "bucket": f"synthetic {target:g} s"})
    return made


def timed_transcription(loaded: LoadedModel, group: list[dict]) -> tuple[float, list[str]]:
    began = perf_counter()
    signals = [prepare_audio(r["waveform"], r["sample_rate"]) for r in group]
    texts = transcribe_signals(loaded, signals)
    return perf_counter() - began, texts


def timed_batch(loaded: LoadedModel, group: list[dict]) -> float:
    return timed_transcription(loaded, group)[0]


def accuracy(reference: str, prediction: str) -> tuple[ErrorStats, ErrorStats]:
    prediction = normalize_transcript(prediction, NORMALIZATION)
    return word_stats(reference, prediction), character_stats(reference, prediction)


def warm_up(loaded: LoadedModel, records: list[dict], runs: int) -> None:
    for index in range(runs):
        timed_batch(loaded, [records[index % len(records)]])


def describe(values: list[float]) -> dict:
    return {"median": median(values), "mean": mean(values), "std": stdev(values) if len(values) > 1 else 0.0,
            "min": min(values), "max": max(values)}


def per_utterance(loaded: LoadedModel, records: list[dict], repeats: int) -> list[dict]:
    rows = []
    for number, record in enumerate(records, start=1):
        runs = [timed_transcription(loaded, [record]) for _ in range(repeats)]
        times = [elapsed for elapsed, _ in runs]
        stats = describe(times)
        duration = record["duration_seconds"]
        row = {
            "record_id": record["record_id"],
            "synthetic": record["synthetic"],
            "duration_seconds": round(duration, 6),
            "bucket": record.get("bucket") or duration_bucket(duration),
            "latency_median": stats["median"],
            "latency_mean": stats["mean"],
            "latency_std": stats["std"],
            "rtf_median": stats["median"] / duration,
            "times": times,
            "reference": record.get("reference"),
            "prediction": runs[-1][1][0],
        }
        if row["reference"] is not None:  # synthetic inputs are cut mid-utterance and have no reference
            words, chars = accuracy(row["reference"], row["prediction"])
            row.update(wer=words.rate, cer=chars.rate, word_stats=words.to_dict(), char_stats=chars.to_dict())
        rows.append(row)
        if number % 25 == 0 or number == len(records):
            print(f"  {number}/{len(records)} utterances", flush=True)
    return rows


def group_summary(rows: list[dict]) -> list[dict]:
    groups: dict[str, list[dict]] = {}
    for row in rows:
        groups.setdefault(row["bucket"], []).append(row)
    order = BUCKETS + sorted(label for label in groups if label not in BUCKETS)
    summary = []
    for label in [label for label in order if label in groups] + ["all real"]:
        members = groups.get(label) or [row for row in rows if not row["synthetic"]]
        audio = sum(row["duration_seconds"] for row in members)
        busy = sum(row["latency_median"] for row in members)
        rtfs = [row["rtf_median"] for row in members]
        scored = [row for row in members if row["reference"] is not None]
        words, chars = ErrorStats(), ErrorStats()
        for row in scored:
            word, char = accuracy(row["reference"], row["prediction"])
            words.merge(word)
            chars.merge(char)
        summary.append({
            "wer": words.rate if scored else None,
            "cer": chars.rate if scored else None,
            "group": label,
            "utterances": len(members),
            "mean_duration_seconds": audio / len(members),
            "median_latency_seconds": median(row["latency_median"] for row in members),
            "rtf_median": median(rtfs),
            "rtf_mean": mean(rtfs),
            "rtf_std": stdev(rtfs) if len(rtfs) > 1 else 0.0,
            "rtf_aggregate": busy / audio,
            "throughput_audio_seconds_per_second": audio / busy,
        })
    return summary


def batch_sizes(loaded: LoadedModel, records: list[dict], sizes: list[int], repeats: int) -> list[dict]:
    audio = sum(r["duration_seconds"] for r in records)
    rows = []
    for size in sizes:
        groups = [records[start:start + size] for start in range(0, len(records), size)]
        timed_batch(loaded, groups[0])  # warm-up for this padded shape
        totals = [sum(timed_batch(loaded, group) for group in groups) for _ in range(repeats)]
        stats = describe(totals)
        rows.append({
            "batch_size": size,
            "utterances": len(records),
            "audio_seconds": audio,
            "total_seconds_median": stats["median"],
            "total_seconds_std": stats["std"],
            "utterances_per_second": len(records) / stats["median"],
            "throughput_audio_seconds_per_second": audio / stats["median"],
            "rtf": stats["median"] / audio,
            "times": totals,
        })
        print(f"  batch size {size}: {stats['median']:.2f} s for {len(records)} utterances", flush=True)
    return rows


def checkpoint_comparison(loaded: LoadedModel, other: LoadedModel, records: list[dict], repeats: int) -> list[dict]:
    rows = []
    for model in (loaded, other):
        warm_up(model, records, 2)
        times = [sum(timed_batch(model, [r]) for r in records) for _ in range(repeats)]
        audio = sum(r["duration_seconds"] for r in records)
        rows.append({"checkpoint": model.checkpoint.as_posix(), "utterances": len(records),
                     "total_seconds_median": median(times), "rtf": median(times) / audio, "times": times})
    return rows


def fmt(value: float, digits: int = 3) -> str:
    return f"{value:.{digits}f}"


def pct(value: float | None) -> str:
    return "n/a" if value is None else f"{value * 100:.1f}%"


def table(headers: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    return "\n".join(lines + ["| " + " | ".join(row) + " |" for row in rows])


def render(results: dict) -> str:
    env, protocol = results["environment"], results["protocol"]
    parts = [
        "# Hasil E6: efisiensi inference",
        "",
        f"Checkpoint `{results['model']['checkpoint']}` pada {env['processor']} ({env['device']}, "
        f"{env['torch_threads']} thread PyTorch, torch {env['torch']}, {env['platform']}). "
        f"Warm-up {protocol['warmup']} kali, {protocol['repeats']} pengulangan per pengukuran. "
        f"Waktu memuat model: {fmt(results['load_seconds'], 2)} detik.",
        "",
        "## Latensi dan RTF per durasi (batch size 1)",
        "",
        table(["Kelompok", "Ujaran", "Rerata durasi (s)", "Median latensi (s)", "Median RTF",
               "RTF rerata ± std", "Throughput (s audio/s)", "WER", "CER"],
              [[g["group"], str(g["utterances"]), fmt(g["mean_duration_seconds"], 2),
                fmt(g["median_latency_seconds"]), fmt(g["rtf_median"]),
                f"{fmt(g['rtf_mean'])} ± {fmt(g['rtf_std'])}", fmt(g["throughput_audio_seconds_per_second"], 1),
                pct(g["wer"]), pct(g["cer"])]
               for g in results["duration_groups"]]),
        "",
        f"WER dan CER dihitung dari transkripsi yang dihasilkan saat pengukuran, dengan normalisasi "
        f"`{NORMALIZATION}` seperti `src.evaluation.evaluate`. Audio sintetis dipotong di tengah ujaran sehingga "
        "tidak memiliki referensi.",
    ]
    if results["batch_sizes"]:
        parts += ["", "## Throughput per batch size", "",
                  table(["Batch size", "Ujaran", "Total (s)", "Ujaran/s", "Throughput (s audio/s)", "RTF"],
                        [[str(b["batch_size"]), str(b["utterances"]),
                          f"{fmt(b['total_seconds_median'], 2)} ± {fmt(b['total_seconds_std'], 2)}",
                          fmt(b["utterances_per_second"], 2), fmt(b["throughput_audio_seconds_per_second"], 1),
                          fmt(b["rtf"])] for b in results["batch_sizes"]])]
    if results["checkpoint_comparison"]:
        parts += ["", "## Pengaruh bobot checkpoint", "",
                  table(["Checkpoint", "Ujaran", "Total (s)", "RTF"],
                        [[f"`{c['checkpoint']}`", str(c["utterances"]), fmt(c["total_seconds_median"], 2),
                          fmt(c["rtf"])] for c in results["checkpoint_comparison"]])]
    return "\n".join(parts) + "\n"


def plot(results: dict, output: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = results["utterances"]
    real = [row for row in rows if not row["synthetic"]]
    synthetic = [row for row in rows if row["synthetic"]]
    figure, axis = plt.subplots(figsize=(7, 4.2))
    axis.scatter([r["duration_seconds"] for r in real], [r["rtf_median"] for r in real],
                 s=14, alpha=0.6, color="#2a6f97", label="Ujaran test")
    if synthetic:
        axis.scatter([r["duration_seconds"] for r in synthetic], [r["rtf_median"] for r in synthetic],
                     s=30, marker="D", color="#c8553d", label="Sintetis (gabungan ujaran)")
    axis.set_xlabel("Durasi audio (detik)")
    axis.set_ylabel("RTF (waktu proses / durasi)")
    axis.set_title(f"RTF terhadap durasi audio, batch size 1 ({results['environment']['device']})")
    axis.set_ylim(bottom=0)
    axis.grid(alpha=0.3)
    axis.legend()
    figure.tight_layout()
    figure.savefig(output / "rtf_vs_duration.png", dpi=150)
    plt.close(figure)

    if results["batch_sizes"]:
        sizes = results["batch_sizes"]
        figure, axis = plt.subplots(figsize=(6, 4))
        axis.bar([str(b["batch_size"]) for b in sizes], [b["throughput_audio_seconds_per_second"] for b in sizes],
                 color="#2a6f97")
        for index, b in enumerate(sizes):
            axis.text(index, b["throughput_audio_seconds_per_second"], fmt(b["throughput_audio_seconds_per_second"], 1),
                      ha="center", va="bottom")
        axis.set_xlabel("Batch size")
        axis.set_ylabel("Throughput (detik audio per detik)")
        axis.set_title(f"Throughput per batch size, {sizes[0]['utterances']} ujaran")
        axis.grid(axis="y", alpha=0.3)
        figure.tight_layout()
        figure.savefig(output / "throughput_vs_batch_size.png", dpi=150)
        plt.close(figure)


def write_utterances(path: Path, rows: list[dict]) -> None:
    fields = ["record_id", "synthetic", "duration_seconds", "bucket", "latency_median", "latency_mean",
              "latency_std", "rtf_median", "wer", "cer", "reference", "prediction"]
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="E6: inference time, throughput, and RTF")
    add_model_arguments(parser)
    parser.add_argument("--manifest", type=Path, default=Path("data/preprocessed/preprocessed_manifest.csv"))
    parser.add_argument("--raw-manifest", type=Path, default=Path("data/splits/manifest.csv"),
                        help="manifest with raw audio_path per record_id")
    parser.add_argument("--data-root", type=Path, default=Path("."), help="root for raw audio paths")
    parser.add_argument("--split", choices=SPLITS, default="test")
    parser.add_argument("--output", type=Path, default=Path("experiments/inference_efficiency/results"))
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--limit", type=int, help="only the first N records (quick check)")
    parser.add_argument("--synthetic", type=float, nargs="*", default=[30.0, 60.0], metavar="SECONDS")
    parser.add_argument("--synthetic-count", type=int, default=5)
    parser.add_argument("--batch-sizes", type=int, nargs="*", default=[1, 2, 4, 8])
    parser.add_argument("--batch-subset", type=int, default=40)
    parser.add_argument("--compare-checkpoint", type=Path, help="second checkpoint for the weight-independence check")
    parser.add_argument("--compare-count", type=int, default=20)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--no-plots", action="store_true")
    return parser


def run(options) -> dict:
    counts = (options.warmup, options.synthetic_count, options.batch_subset, options.compare_count)
    if options.repeats < 1 or min(counts) < 0 or any(size < 1 for size in options.batch_sizes):
        raise ValueError("--repeats and batch sizes must be positive; counts must not be negative")
    if options.output.exists() and any(options.output.iterdir()):
        raise ValueError(f"{options.output}: choose an empty output directory")

    began = perf_counter()
    loaded = load_model(options.checkpoint, options.device, options.decoder)
    load_seconds = perf_counter() - began
    print(f"model loaded in {load_seconds:.2f} s on {loaded.device}", flush=True)
    records = read_audio(options.manifest, options.raw_manifest, options.split, options.limit, options.data_root)
    synthetic = synthetic_records(records, options.synthetic, options.synthetic_count, options.seed)

    warm_up(loaded, records, options.warmup)
    print(f"per-utterance timing: {len(records)} real + {len(synthetic)} synthetic", flush=True)
    rows = per_utterance(loaded, records + synthetic, options.repeats)

    subset = Random(options.seed).sample(records, min(options.batch_subset, len(records)))
    print(f"batch-size timing on {len(subset)} utterances", flush=True)
    sizes = batch_sizes(loaded, subset, options.batch_sizes, options.repeats) if subset else []

    comparison = []
    if options.compare_checkpoint is not None:
        other = load_model(options.compare_checkpoint, options.device, options.decoder)
        print("checkpoint comparison", flush=True)
        comparison = checkpoint_comparison(loaded, other, records[:options.compare_count], options.repeats)

    results = {
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "model": loaded.info(),
        "environment": environment(loaded),
        "protocol": {
            "timed": "preprocessing + forward pass + greedy decoding; file reading and model loading excluded",
            "input": f"raw {options.split}-split audio from {options.raw_manifest.as_posix()}",
            "warmup": options.warmup, "repeats": options.repeats, "statistic": "median over repeats",
            "synthetic_seconds": options.synthetic, "synthetic_count": options.synthetic_count,
            "batch_sizes": options.batch_sizes, "batch_subset": len(subset), "seed": options.seed,
            "limit": options.limit,
        },
        "load_seconds": load_seconds,
        "duration_groups": group_summary(rows),
        "batch_sizes": sizes,
        "checkpoint_comparison": comparison,
        "utterances": rows,
    }
    options.output.mkdir(parents=True, exist_ok=True)
    save_json(options.output / "results.json", results)
    write_utterances(options.output / "per_utterance.csv", rows)
    (options.output / "summary.md").write_text(render(results), encoding="utf-8")
    if not options.no_plots:
        plot(results, options.output)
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
