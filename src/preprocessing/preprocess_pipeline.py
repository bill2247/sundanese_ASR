"""Preprocessing pipeline for the Sundanese ASR corpus.

Stages (run all with ``python -m src.preprocessing.preprocess_pipeline``):

1. **audio**: load -> mono -> 16 kHz -> normalize -> quality report -> 16-bit
   WAV. Records whose metadata ``quality`` is ``Reject`` are skipped.
2. **transcript**: normalize each transcript with a named preset from
   ``src.tokenizer.normalize_transcript`` (raw text kept alongside). Records
   are excluded when listed in ``data/curation/excluded_records.csv`` or when
   normalization raises a blocking warning (e.g. digits).
3. **combine**: join both by ``record_id``. A record is usable only when both
   stages are ``ok``.
4. **tokenizer**: rebuild the CTC character vocabulary from the *train*
   rows of the combined manifest (``src.tokenizer.build_vocabulary``) into
   ``--tokenizer-dir`` (default ``data/tokenizer``).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import sys
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import scipy

from .audio_loader import AudioData, AudioLoadError, load_audio, read_manifest, save_wav_pcm16
from .normalize_audio import NORMALIZATION_METHODS, AudioNormalizationConfig, analyze_signal, normalize_signal
from .resample_audio import CHANNEL_POLICIES, TARGET_SAMPLE_RATE, resample, to_mono
from ..tokenizer.build_vocabulary import build_vocabulary
from ..tokenizer.normalize_transcript import PRESETS, get_preset, normalize_transcript_detailed


PASSTHROUGH_COLUMNS = ("record_id", "split", "source_id", "speaker_id", "speaker_local_id", "audio_path", "quality")
DEFAULT_EXCLUDED_QUALITY = ("Reject",)
MANIFEST_COLUMNS = PASSTHROUGH_COLUMNS + (
    "status",
    "resolved_audio_path",
    "path_resolution",
    "processed_audio_path",
    "orig_sample_rate",
    "orig_channels",
    "orig_bit_depth",
    "orig_duration_seconds",
    "resampled",
    "sample_rate",
    "num_samples",
    "duration_seconds",
    "gain_db",
    "gain_limited",
    "input_peak_dbfs",
    "input_rms_dbfs",
    "input_clipped_fraction",
    "input_dc_offset",
    "leading_silence_seconds",
    "trailing_silence_seconds",
    "output_peak_dbfs",
    "issues",
    "error_reason",
    "error_message",
)
ISSUE_COLUMNS = ("record_id", "audio_path", "status", "issues", "error_reason", "error_message")


@dataclass(frozen=True)
class AudioPreprocessingConfig:
    target_sample_rate: int = TARGET_SAMPLE_RATE
    channel_policy: str = "mean"
    normalization: AudioNormalizationConfig = field(default_factory=AudioNormalizationConfig)
    exclude_quality: tuple[str, ...] = DEFAULT_EXCLUDED_QUALITY

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ProcessedAudio:
    signal: np.ndarray  # float32 mono at target rate, in [-1, 1]
    sample_rate: int
    stats: dict[str, Any]


def preprocess_audio(audio: AudioData, config: AudioPreprocessingConfig = AudioPreprocessingConfig()) -> ProcessedAudio:
    mono = to_mono(audio.waveform, config.channel_policy)
    # Quality is measured on the original mono signal, before resampling or gain.
    quality = analyze_signal(mono, audio.sample_rate, config.normalization)
    signal = resample(mono, audio.sample_rate, config.target_sample_rate)
    signal, norm_info = normalize_signal(signal, config.target_sample_rate, config.normalization)
    issues = list(quality["issues"])
    if norm_info["gain_limited"]:
        issues.append("gain_limited")
    output_peak = float(np.max(np.abs(signal))) if len(signal) else 0.0
    stats = {
        "orig_sample_rate": audio.sample_rate,
        "orig_channels": audio.num_channels,
        "orig_bit_depth": audio.bit_depth,
        "orig_duration_seconds": round(audio.duration_seconds, 6),
        "resampled": audio.sample_rate != config.target_sample_rate,
        "sample_rate": config.target_sample_rate,
        "num_samples": len(signal),
        "duration_seconds": round(len(signal) / config.target_sample_rate, 6),
        "gain_db": norm_info["gain_db"],
        "gain_limited": norm_info["gain_limited"],
        "input_peak_dbfs": quality["peak_dbfs"],
        "input_rms_dbfs": quality["rms_dbfs"],
        "input_clipped_fraction": quality["clipped_fraction"],
        "input_dc_offset": quality["dc_offset"],
        "leading_silence_seconds": quality["leading_silence_seconds"],
        "trailing_silence_seconds": quality["trailing_silence_seconds"],
        "output_peak_dbfs": round(20 * np.log10(output_peak), 3) if output_peak > 0 else float("-inf"),
        "issues": issues,
    }
    return ProcessedAudio(signal=signal, sample_rate=config.target_sample_rate, stats=stats)


def processed_relative_path(row: dict[str, str]) -> Path:
    source = row.get("source_id") or "unknown_source"
    speaker = row.get("speaker_local_id") or row.get("speaker_id", "unknown_speaker").split(":")[-1]
    stem = Path(row.get("audio_filename") or row["audio_path"]).stem
    return Path("audio") / source / speaker / f"{stem}.wav"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _write_csv(path: Path, columns: tuple[str, ...], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def run_audio_stage(
    manifest_path: Path,
    data_root: Path,
    output_dir: Path,
    config: AudioPreprocessingConfig = AudioPreprocessingConfig(),
    write_audio: bool = True,
    limit: int | None = None,
) -> dict[str, Any]:
    rows = read_manifest(manifest_path)
    if limit is not None:
        rows = rows[:limit]

    targets = [processed_relative_path(row) for row in rows]
    collisions = [str(path) for path, count in Counter(p.as_posix().lower() for p in targets).items() if count > 1]
    if collisions:
        raise ValueError(f"processed output paths collide: {collisions[:10]}")

    out_rows: list[dict[str, Any]] = []
    issue_rows: list[dict[str, Any]] = []
    status_counts: Counter[str] = Counter()
    issue_counts: Counter[str] = Counter()
    error_counts: Counter[str] = Counter()
    input_formats: Counter[str] = Counter()
    resolution_counts: Counter[str] = Counter()

    excluded_values = {value.strip().lower() for value in config.exclude_quality}
    if excluded_values and rows and "quality" not in rows[0]:
        raise ValueError(f"exclude_quality={config.exclude_quality} needs a 'quality' column in {manifest_path}")
    exclusion_counts: Counter[str] = Counter()

    for index, row in enumerate(rows):
        out = {name: row.get(name, "") for name in PASSTHROUGH_COLUMNS}
        quality = row.get("quality", "").strip()
        if quality.lower() in excluded_values:
            out.update(status="excluded", error_reason="excluded_quality", error_message=f"metadata quality = {quality}")
            exclusion_counts[quality] += 1
            status_counts["excluded"] += 1
            out_rows.append(out)
            issue_rows.append(out)
            continue
        try:
            audio = load_audio(row["audio_path"], data_root, row["record_id"])
            audio.metadata = row
            input_formats[f"{audio.sample_rate}Hz/{audio.num_channels}ch/{audio.bit_depth}bit"] += 1
            processed = preprocess_audio(audio, config)
            relative = targets[index]
            if write_audio:
                save_wav_pcm16(output_dir / relative, processed.signal, processed.sample_rate)
            try:
                resolved = audio.path.relative_to(data_root).as_posix()
            except ValueError:
                resolved = audio.path.as_posix()
            out.update(
                processed.stats,
                status="ok",
                resolved_audio_path=resolved,
                path_resolution=audio.path_resolution,
                processed_audio_path=relative.as_posix() if write_audio else "",
            )
            resolution_counts[audio.path_resolution] += 1
            out["issues"] = ";".join(processed.stats["issues"])
            issue_counts.update(processed.stats["issues"])
        except AudioLoadError as failure:
            out.update(status="failed", error_reason=failure.reason, error_message=failure.message)
            error_counts[failure.reason] += 1
        except Exception as failure:  # keep going, but never hide the record
            out.update(status="failed", error_reason="processing_error", error_message=f"{type(failure).__name__}: {failure}")
            error_counts["processing_error"] += 1
        status_counts[out["status"]] += 1
        out_rows.append(out)
        if out["status"] != "ok" or out.get("issues"):
            issue_rows.append(out)
        if (index + 1) % 250 == 0:
            print(f"  processed {index + 1}/{len(rows)}", file=sys.stderr)

    _write_csv(output_dir / "audio_manifest.csv", MANIFEST_COLUMNS, out_rows)
    _write_csv(output_dir / "audio_issues.csv", ISSUE_COLUMNS, issue_rows)

    ok_rows = [r for r in out_rows if r["status"] == "ok"]
    report = {
        "stage": "audio",
        "input_manifest": manifest_path.as_posix(),
        "input_manifest_sha256": _sha256(manifest_path),
        "data_root": data_root.as_posix(),
        "limit": limit,
        "write_audio": write_audio,
        "config": config.to_dict(),
        "counts": {
            "input_records": len(rows),
            "ok": status_counts["ok"],
            "failed": status_counts["failed"],
            "excluded": status_counts["excluded"],
            "resampled": sum(1 for r in ok_rows if r["resampled"]),
            "records_with_issues": sum(1 for r in ok_rows if r["issues"]),
        },
        "input_formats": dict(sorted(input_formats.items())),
        "path_resolution": dict(sorted(resolution_counts.items())),
        "excluded_by_quality": dict(sorted(exclusion_counts.items())),
        "excluded_by_split": dict(sorted(Counter(r["split"] for r in out_rows if r["status"] == "excluded").items())),
        "error_reasons": dict(sorted(error_counts.items())),
        "quality_issues": dict(sorted(issue_counts.items())),
        "output_total_duration_seconds": round(sum(r["duration_seconds"] for r in ok_rows), 3),
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    _write_json(output_dir / "audio_preprocessing_report.json", report)
    return report


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return [dict(row) for row in csv.DictReader(stream)]


TRANSCRIPT_COLUMNS = (
    "record_id", "split", "source_id", "speaker_id", "status",
    "transcript_raw", "transcript_normalized", "normalization_preset",
    "warnings", "exclusion_reason", "exclusion_note",
)
# Digits: spoken form unknown (Sundanese vs Indonesian numerals), so the CTC
# target would not match the audio. Empty / unexpected characters: no usable target.
DEFAULT_EXCLUDE_ON_WARNINGS = ("empty_transcript", "contains_digits", "unexpected_characters")
DEFAULT_CURATION_FILE = Path("data/curation/excluded_records.csv")


@dataclass(frozen=True)
class TranscriptStageConfig:
    preset: str = "default"
    exclude_on_warnings: tuple[str, ...] = DEFAULT_EXCLUDE_ON_WARNINGS

    def to_dict(self) -> dict[str, Any]:
        return {**asdict(self), "normalization": get_preset(self.preset).to_dict()}


def read_curated_exclusions(path: Path) -> dict[str, dict[str, str]]:
    rows = _read_csv(path)
    if rows and not {"record_id", "reason"} <= set(rows[0]):
        raise ValueError(f"{path} needs columns record_id, reason (and optionally note)")
    curated: dict[str, dict[str, str]] = {}
    for line, row in enumerate(rows, start=2):
        record_id = row["record_id"].strip()
        if not record_id or not row["reason"].strip():
            raise ValueError(f"{path} line {line}: empty record_id or reason")
        if record_id in curated:
            raise ValueError(f"{path} line {line}: duplicate record_id {record_id}")
        curated[record_id] = {"reason": row["reason"].strip(), "note": row.get("note", "").strip()}
    return curated


def run_transcript_stage(
    manifest_path: Path,
    output_dir: Path,
    config: TranscriptStageConfig = TranscriptStageConfig(),
    curation_path: Path | None = DEFAULT_CURATION_FILE,
    limit: int | None = None,
) -> dict[str, Any]:
    rows = read_manifest(manifest_path)
    if rows and "transcript" not in rows[0]:
        raise ValueError(f"manifest {manifest_path} has no 'transcript' column")
    if limit is not None:
        rows = rows[:limit]
    normalization = get_preset(config.preset)
    curated = read_curated_exclusions(curation_path) if curation_path else {}
    unknown = sorted(set(curated) - {row["record_id"] for row in rows})
    if unknown and limit is None:
        raise ValueError(f"{curation_path} lists record IDs not in the manifest: {unknown[:10]}")
    exclude_on = set(config.exclude_on_warnings)

    out_rows: list[dict[str, Any]] = []
    warning_counts: Counter[str] = Counter()
    exclusion_counts: Counter[str] = Counter()
    for row in rows:
        result = normalize_transcript_detailed(row["transcript"], normalization)
        warning_counts.update(result.warnings)
        out = {name: row.get(name, "") for name in ("record_id", "split", "source_id", "speaker_id")}
        out.update(
            status="ok",
            transcript_raw=row["transcript"],
            transcript_normalized=result.text,
            normalization_preset=config.preset,
            warnings=";".join(result.warnings),
        )
        blocking = [warning for warning in result.warnings if warning in exclude_on]
        if row["record_id"] in curated:
            entry = curated[row["record_id"]]
            out.update(status="excluded", exclusion_reason=entry["reason"], exclusion_note=entry["note"])
        elif blocking:
            out.update(status="excluded", exclusion_reason=blocking[0], exclusion_note=f"normalized: {result.text}")
        if out["status"] == "excluded":
            exclusion_counts[out["exclusion_reason"]] += 1
        out_rows.append(out)

    _write_csv(output_dir / "transcript_manifest.csv", TRANSCRIPT_COLUMNS, out_rows)

    ok_rows = [r for r in out_rows if r["status"] == "ok"]
    chars_by_split: dict[str, Counter[str]] = {}
    for r in ok_rows:
        chars_by_split.setdefault(r["split"], Counter()).update(r["transcript_normalized"])
    train_chars = set(chars_by_split.get("train", ()))
    report = {
        "stage": "transcript",
        "input_manifest": manifest_path.as_posix(),
        "input_manifest_sha256": _sha256(manifest_path),
        "curation_file": curation_path.as_posix() if curation_path else None,
        "curation_file_sha256": _sha256(curation_path) if curation_path else None,
        "limit": limit,
        "config": config.to_dict(),
        "counts": {
            "input_records": len(rows),
            "ok": len(ok_rows),
            "excluded": len(out_rows) - len(ok_rows),
            "changed_by_normalization": sum(1 for r in out_rows if r["transcript_raw"] != r["transcript_normalized"]),
        },
        "warnings": dict(sorted(warning_counts.items())),
        "excluded_by_reason": dict(sorted(exclusion_counts.items())),
        "excluded_by_split": dict(sorted(Counter(r["split"] for r in out_rows if r["status"] == "excluded").items())),
        # Character inventory of usable normalized text, for the tokenizer step.
        "characters_by_split": {
            split: dict(sorted(counter.items())) for split, counter in sorted(chars_by_split.items())
        },
        "characters_missing_from_train": {
            split: sorted(set(counter) - train_chars) for split, counter in sorted(chars_by_split.items()) if split != "train"
        },
        "environment": {"python": platform.python_version()},
    }
    _write_json(output_dir / "transcript_normalization_report.json", report)
    return report


FINAL_COLUMNS = (
    "record_id", "split", "source_id", "speaker_id",
    "processed_audio_path", "sample_rate", "duration_seconds",
    "transcript_raw", "transcript_normalized",
)
EXCLUSION_COLUMNS = ("record_id", "split", "stage", "reason", "detail")


def combine_stages(output_dir: Path) -> dict[str, Any]:
    audio_rows = _read_csv(output_dir / "audio_manifest.csv")
    text_rows = {row["record_id"]: row for row in _read_csv(output_dir / "transcript_manifest.csv")}
    missing = [row["record_id"] for row in audio_rows if row["record_id"] not in text_rows]
    extra = sorted(set(text_rows) - {row["record_id"] for row in audio_rows})
    if missing or extra:
        raise ValueError(
            f"audio and transcript manifests cover different records (missing transcript: {missing[:5]}, "
            f"missing audio: {extra[:5]}); rerun both stages with the same manifest and --limit"
        )

    final_rows: list[dict[str, Any]] = []
    exclusions: list[dict[str, Any]] = []
    for audio in audio_rows:  # audio manifest keeps the input order
        text = text_rows[audio["record_id"]]
        base = {"record_id": audio["record_id"], "split": audio["split"]}
        if audio["status"] != "ok":
            exclusions.append({**base, "stage": "audio", "reason": audio["error_reason"], "detail": audio["error_message"]})
        elif text["status"] != "ok":
            exclusions.append({**base, "stage": "transcript", "reason": text["exclusion_reason"], "detail": text["exclusion_note"]})
        else:
            final_rows.append({
                **base,
                "source_id": audio["source_id"],
                "speaker_id": audio["speaker_id"],
                "processed_audio_path": audio["processed_audio_path"],
                "sample_rate": audio["sample_rate"],
                "duration_seconds": audio["duration_seconds"],
                "transcript_raw": text["transcript_raw"],
                "transcript_normalized": text["transcript_normalized"],
            })

    _write_csv(output_dir / "preprocessed_manifest.csv", FINAL_COLUMNS, final_rows)
    _write_csv(output_dir / "preprocessing_exclusions.csv", EXCLUSION_COLUMNS, exclusions)

    splits = sorted({row["split"] for row in audio_rows})
    summary = {
        "input_records": len(audio_rows),
        "final_records": len(final_rows),
        "excluded_records": len(exclusions),
        "audio_written": all(row["processed_audio_path"] for row in final_rows),
        "by_split": {
            split: {
                "input": sum(1 for r in audio_rows if r["split"] == split),
                "final": sum(1 for r in final_rows if r["split"] == split),
                "final_speakers": len({r["speaker_id"] for r in final_rows if r["split"] == split}),
                "final_duration_seconds": round(sum(float(r["duration_seconds"]) for r in final_rows if r["split"] == split), 3),
            }
            for split in splits
        },
        "exclusions_by_stage_reason": dict(sorted(Counter(f"{e['stage']}:{e['reason']}" for e in exclusions).items())),
    }
    _write_json(output_dir / "preprocessing_summary.json", summary)
    return summary


def main() -> None:
    defaults = AudioNormalizationConfig()
    parser = argparse.ArgumentParser(description="Preprocessing pipeline: audio stage, transcript stage, combined manifest.")
    parser.add_argument("--stage", choices=("all", "audio", "transcript"), default="all",
                        help="'transcript' does not need the audio files; it reuses an existing audio_manifest.csv to combine")
    parser.add_argument("--manifest", type=Path, default=Path("data/splits/manifest.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/preprocessed"))
    parser.add_argument("--limit", type=int, default=None, help="process only the first N records (smoke test)")

    audio = parser.add_argument_group("audio stage")
    audio.add_argument("--data-root", type=Path, default=Path("."), help="directory that manifest audio_path values are relative to")
    audio.add_argument("--target-sample-rate", type=int, default=TARGET_SAMPLE_RATE)
    audio.add_argument("--channel-policy", choices=CHANNEL_POLICIES, default="mean")
    audio.add_argument("--normalization", choices=NORMALIZATION_METHODS, default=defaults.method)
    audio.add_argument("--target-peak-dbfs", type=float, default=defaults.target_peak_dbfs)
    audio.add_argument("--target-rms-dbfs", type=float, default=defaults.target_rms_dbfs)
    audio.add_argument("--no-remove-dc", action="store_true")
    audio.add_argument("--trim-silence", action="store_true", help="trim leading/trailing silence (off by default)")
    audio.add_argument("--exclude-quality", nargs="*", default=list(DEFAULT_EXCLUDED_QUALITY), metavar="LABEL",
                       help="manifest quality labels to skip (default: Reject); pass with no values to keep everything")
    audio.add_argument("--no-write-audio", action="store_true", help="only analyze and write reports")
    audio.add_argument("--allow-failures", action="store_true", help="exit 0 even if some files fail to load")

    text = parser.add_argument_group("transcript stage")
    text.add_argument("--transcript-preset", choices=sorted(PRESETS), default="default")
    text.add_argument("--exclude-on-warning", nargs="*", default=list(DEFAULT_EXCLUDE_ON_WARNINGS), metavar="WARNING",
                      help="normalization warnings that exclude a record; pass with no values to keep all")
    text.add_argument("--curation-file", type=Path, default=DEFAULT_CURATION_FILE,
                      help="CSV of manually reviewed records to exclude (record_id,reason,note)")
    text.add_argument("--no-curation", action="store_true", help="ignore the curation file")

    tok = parser.add_argument_group("tokenizer")
    tok.add_argument("--tokenizer-dir", type=Path, default=Path("data/tokenizer"))
    tok.add_argument("--skip-tokenizer", action="store_true", help="do not rebuild the vocabulary")
    args = parser.parse_args()

    exit_code = 0
    if args.stage in ("all", "audio"):
        audio_config = AudioPreprocessingConfig(
            target_sample_rate=args.target_sample_rate,
            channel_policy=args.channel_policy,
            exclude_quality=tuple(args.exclude_quality),
            normalization=AudioNormalizationConfig(
                remove_dc=not args.no_remove_dc,
                method=args.normalization,
                target_peak_dbfs=args.target_peak_dbfs,
                target_rms_dbfs=args.target_rms_dbfs,
                trim_silence=args.trim_silence,
            ),
        )
        report = run_audio_stage(args.manifest, args.data_root, args.output_dir, audio_config, not args.no_write_audio, args.limit)
        keys = ("counts", "input_formats", "path_resolution", "excluded_by_split", "error_reasons", "quality_issues")
        print("[audio]", json.dumps({key: report[key] for key in keys}, indent=2))
        if report["counts"]["failed"] and not args.allow_failures:
            print(f"{report['counts']['failed']} record(s) failed; see {args.output_dir / 'audio_issues.csv'}", file=sys.stderr)
            exit_code = 1

    if args.stage in ("all", "transcript"):
        text_config = TranscriptStageConfig(preset=args.transcript_preset, exclude_on_warnings=tuple(args.exclude_on_warning))
        report = run_transcript_stage(
            args.manifest, args.output_dir, text_config, None if args.no_curation else args.curation_file, args.limit
        )
        keys = ("counts", "warnings", "excluded_by_reason", "excluded_by_split", "characters_missing_from_train")
        print("[transcript]", json.dumps({key: report[key] for key in keys}, indent=2, ensure_ascii=False))

    if (args.output_dir / "audio_manifest.csv").exists() and (args.output_dir / "transcript_manifest.csv").exists():
        summary = combine_stages(args.output_dir)
        print("[combined]", json.dumps(summary, indent=2))
        if args.limit is not None:
            print("[tokenizer] skipped: --limit gives a partial training split", file=sys.stderr)
        elif not args.skip_tokenizer:
            report = build_vocabulary(
                args.output_dir / "preprocessed_manifest.csv", args.tokenizer_dir,
                normalization_preset=args.transcript_preset,
            )
            print("[tokenizer]", json.dumps({
                "vocab_size": report["vocab_size"],
                "unknown_characters": {s: c["unknown_characters"] for s, c in report["coverage"].items()},
                "ctc_length_violations": len(report["ctc_length_check"]["violations"]),
            }, indent=2, ensure_ascii=False))
    else:
        print("[combined] skipped: run both stages to build preprocessed_manifest.csv", file=sys.stderr)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()

