"""Summarize the canonical corpus, speaker groups, and train/val/test splits.

Run from the repository root:

    python -m src.data.dataset_statistics

Outputs deterministic JSON/Markdown summaries and a per-speaker CSV. Source
datasets and the canonical manifest are read without modification.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable


TEXT_WORD = re.compile(r"\S+", flags=re.UNICODE)
REQUIRED_FIELDS = ("audio_path", "transcript", "speaker_id", "source_id")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    if not path.is_file():
        return [], []
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        return list(reader.fieldnames or []), [dict(row) for row in reader]


def numeric(value: Any) -> float | None:
    try:
        if value is None or str(value).strip() == "":
            return None
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def percentile(values: list[float], p: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * p / 100.0
    low = int(math.floor(position))
    high = int(math.ceil(position))
    if low == high:
        return ordered[low]
    fraction = position - low
    return ordered[low] * (1.0 - fraction) + ordered[high] * fraction


def distribution(values: list[float]) -> dict[str, float | int | None]:
    if not values:
        return {"count": 0, "min": None, "mean": None, "p10": None, "p25": None, "p50": None, "p75": None, "p90": None, "max": None}
    return {
        "count": len(values),
        "min": min(values),
        "mean": sum(values) / len(values),
        "p10": percentile(values, 10),
        "p25": percentile(values, 25),
        "p50": percentile(values, 50),
        "p75": percentile(values, 75),
        "p90": percentile(values, 90),
        "max": max(values),
    }


def enrich(row: dict[str, str]) -> dict[str, Any]:
    transcript = row.get("transcript", "") or ""
    clean_transcript = transcript.strip()
    duration = numeric(row.get("audio_duration_seconds"))
    if duration is None:
        duration = numeric(row.get("duration_seconds"))
    return {
        **row,
        "_duration": duration,
        "_transcript_chars": len(clean_transcript),
        "_transcript_words": len(TEXT_WORD.findall(clean_transcript)),
        "_pitch": numeric(row.get("estimated_pitch_median_hz")),
    }


def summarize_records(rows: list[dict[str, Any]]) -> dict[str, Any]:
    durations = [row["_duration"] for row in rows if row["_duration"] is not None]
    word_lengths = [float(row["_transcript_words"]) for row in rows]
    char_lengths = [float(row["_transcript_chars"]) for row in rows]
    pitches = [row["_pitch"] for row in rows if row["_pitch"] is not None]
    source_counts = Counter(row.get("source_id", "") for row in rows)
    split_counts = Counter(row.get("split", "unassigned") or "unassigned" for row in rows)
    return {
        "records": len(rows),
        "speakers": len({row.get("speaker_id", "") for row in rows if row.get("speaker_id")}),
        "source_counts": dict(sorted(source_counts.items())),
        "split_counts": dict(sorted(split_counts.items())),
        "duration_seconds": {
            "total": sum(durations),
            **distribution(durations),
        },
        "transcript_words": distribution(word_lengths),
        "transcript_characters": distribution(char_lengths),
        "estimated_pitch_hz": distribution(pitches),
        "pitch_coverage": len(pitches) / len(rows) if rows else 0.0,
        "missing_required_fields": {
            field: sum(not str(row.get(field, "") or "").strip() for row in rows)
            for field in REQUIRED_FIELDS
        },
    }


def group_rows(rows: list[dict[str, Any]], key_fields: tuple[str, ...]) -> dict[tuple[str, ...], list[dict[str, Any]]]:
    groups: dict[tuple[str, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[tuple(str(row.get(field, "") or "") for field in key_fields)].append(row)
    return groups


def _add_excluded_annotation(details: dict[tuple[str, int], set[str]], source_file: str, row_number: Any, reason: str) -> None:
    try:
        number = int(row_number)
    except (TypeError, ValueError):
        return
    details[(source_file, number)].add(reason)


def exclusion_summary(merge_report: dict[str, Any], split_report: dict[str, Any]) -> dict[str, Any]:
    annotation_exclusions: dict[tuple[str, int], set[str]] = defaultdict(set)
    metadata_unmatched = []
    audio_unmerged = []
    duplicate_keys = []
    duplicate_metadata_keys = []
    duplicate_audio_keys = []
    missing_file_rows = []
    source_failures = []
    repaired_references = []
    for source in merge_report.get("sources", []):
        source_id = source.get("source_id", "")
        for row in source.get("unmapped_annotation_rows", []):
            reason = "; ".join(row.get("reasons", [])) or "unmapped annotation"
            _add_excluded_annotation(annotation_exclusions, row.get("source_file", ""), row.get("row_number"), reason)
        for row in source.get("missing_file_column_or_value", []):
            if row.get("kind") == "annotation":
                _add_excluded_annotation(annotation_exclusions, row.get("source_file", ""), row.get("row_number"), row.get("reason", "missing filename"))
                missing_file_rows.append(row)
        for duplicate in source.get("duplicate_annotation_keys", []):
            duplicate_keys.append({"source_id": source_id, **duplicate})
            for location in duplicate.get("source_rows", []):
                source_file, _, row_number = location.rpartition(":")
                _add_excluded_annotation(annotation_exclusions, f"dataset_{source_id}/annotation/{source_file}", row_number, "duplicate annotation filename")
        duplicate_metadata_keys.extend({"source_id": source_id, **row} for row in source.get("duplicate_metadata_keys", []))
        duplicate_audio_keys.extend({"source_id": source_id, **row} for row in source.get("duplicate_audio_keys", []))
        metadata_unmatched.extend({"source_id": source_id, **row} for row in source.get("metadata_without_annotation", []))
        audio_unmerged.extend({"source_id": source_id, "audio_path": path} for path in source.get("audio_without_merged_record", []))
        source_failures.extend({"source_id": source_id, "reason": reason} for reason in source.get("unmapped_source", []))
        repaired_references.extend({"source_id": source_id, **row} for row in source.get("repaired_annotation_references", []))

    missing_canonical = merge_report.get("records_missing_required_fields", [])
    split_feature_errors = split_report.get("feature_errors", [])
    return {
        "excluded_annotation_rows": len(annotation_exclusions),
        "excluded_annotation_details": [
            {"source_file": source_file, "row_number": row_number, "reasons": sorted(reasons)}
            for (source_file, row_number), reasons in sorted(annotation_exclusions.items())
        ],
        "missing_file_value_rows": len(missing_file_rows),
        "metadata_without_annotation": len(metadata_unmatched),
        "audio_without_merged_record": len(audio_unmerged),
        "duplicate_annotation_keys": duplicate_keys,
        "duplicate_metadata_keys": duplicate_metadata_keys,
        "duplicate_audio_keys": duplicate_audio_keys,
        "canonical_records_missing_required_fields": missing_canonical,
        "unmapped_source_failures": source_failures,
        "repaired_annotation_references": repaired_references,
        "split_audio_feature_errors": split_feature_errors,
        "counts_by_reason": {
            "unmapped_annotation_rows": sum(len(source.get("unmapped_annotation_rows", [])) for source in merge_report.get("sources", [])),
            "missing_file_column_or_value": len(missing_file_rows),
            "metadata_without_annotation": len(metadata_unmatched),
            "audio_without_merged_record": len(audio_unmerged),
            "duplicate_annotation_keys": len(duplicate_keys),
            "duplicate_metadata_keys": len(duplicate_metadata_keys),
            "duplicate_audio_keys": len(duplicate_audio_keys),
            "canonical_records_missing_required_fields": len(missing_canonical),
            "unmapped_source_failures": len(source_failures),
            "split_audio_feature_errors": len(split_feature_errors),
        },
    }


def percent(value: Any) -> str:
    try:
        return f"{100.0 * float(value):.1f}%"
    except (TypeError, ValueError):
        return "—"


def fmt_number(value: Any, digits: int = 2) -> str:
    if value is None:
        return "—"
    return f"{float(value):,.{digits}f}"


def markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    lines.extend("| " + " | ".join(row) + " |" for row in rows)
    return "\n".join(lines)


def build_markdown(report: dict[str, Any], input_paths: dict[str, str]) -> str:
    overall = report["overall"]
    lines = [
        "# Statistik Dataset Sundanese ASR",
        "",
        "Laporan ini dihasilkan secara deterministik oleh `src/data/dataset_statistics.py`.",
        "Jalankan ulang setelah manifest berubah:",
        "",
        "```bash",
        "python -m src.data.dataset_statistics",
        "```",
        "",
        "## Ringkasan keseluruhan",
        "",
        markdown_table(
            ["Ukuran", "Hasil"],
            [
                ["Ujaran", str(overall["records"])],
                ["Speaker source-scoped", str(overall["speakers"])],
                ["Total durasi", f"{fmt_number(overall['duration_seconds']['total'])} detik ({fmt_number(overall['duration_seconds']['total'] / 3600)} jam)"],
                ["Median durasi ujaran", f"{fmt_number(overall['duration_seconds']['p50'])} detik"],
                ["P90 durasi ujaran", f"{fmt_number(overall['duration_seconds']['p90'])} detik"],
                ["Median panjang transkrip", f"{fmt_number(overall['transcript_words']['p50'], 0)} kata; {fmt_number(overall['transcript_characters']['p50'], 0)} karakter"],
                ["Pitch F0 terestimasi", f"{overall['estimated_pitch_hz']['count']} ujaran ({percent(overall['pitch_coverage'])})"],
                ["Median estimasi pitch", f"{fmt_number(overall['estimated_pitch_hz']['p50'])} Hz"],
            ],
        ),
        "",
        "## Distribusi menurut sumber",
        "",
    ]
    source_rows = []
    for source_id, summary in report["by_source"].items():
        source_rows.append([
            source_id,
            str(summary["records"]),
            str(summary["speakers"]),
            fmt_number(summary["duration_seconds"]["total"]),
            fmt_number(summary["duration_seconds"]["p50"]),
            fmt_number(summary["transcript_words"]["p50"], 0),
            percent(summary["pitch_coverage"]),
        ])
    lines.append(markdown_table(["Sumber", "Ujaran", "Speaker", "Durasi total (detik)", "Median durasi (detik)", "Median kata", "Coverage pitch"], source_rows))
    lines.extend(["", "## Distribusi menurut split", ""])
    split_rows = []
    for split_name, summary in report["by_split"].items():
        split_rows.append([
            split_name,
            str(summary["records"]),
            str(summary["speakers"]),
            fmt_number(summary["duration_seconds"]["total"]),
            fmt_number(summary["duration_seconds"]["p50"]),
            fmt_number(summary["transcript_words"]["p50"], 0),
            fmt_number(summary["estimated_pitch_hz"]["p50"]),
            percent(summary["pitch_coverage"]),
        ])
    lines.append(markdown_table(["Split", "Ujaran", "Speaker", "Durasi total (detik)", "Median durasi (detik)", "Median kata", "Median pitch (Hz)", "Coverage pitch"], split_rows))
    lines.extend(["", "## Distribusi sumber di tiap split", ""])
    source_split_rows = []
    for source_split, summary in report["by_source_and_split"].items():
        source_id, split_name = source_split.split("/", 1)
        source_split_rows.append([
            source_id,
            split_name,
            str(summary["records"]),
            str(summary["speakers"]),
            fmt_number(summary["duration_seconds"]["total"]),
        ])
    lines.append(markdown_table(["Sumber", "Split", "Ujaran", "Speaker", "Durasi total (detik)"], source_split_rows))
    lines.extend(["", "## Panjang transkrip", "", "Panjang dihitung setelah whitespace di tepi dibuang; kata dipisahkan berdasarkan whitespace dan karakter dihitung sebagai code point Unicode.", ""])
    text_rows = []
    for label, summary in [("Semua data", overall), *[(source_id, data) for source_id, data in report["by_source"].items()]]:
        text_rows.append([
            label,
            str(summary["records"]),
            fmt_number(summary["transcript_words"]["mean"], 1),
            fmt_number(summary["transcript_words"]["p50"], 0),
            fmt_number(summary["transcript_words"]["p90"], 0),
            fmt_number(summary["transcript_characters"]["mean"], 1),
            fmt_number(summary["transcript_characters"]["p50"], 0),
            fmt_number(summary["transcript_characters"]["p90"], 0),
        ])
    lines.append(markdown_table(["Kelompok", "Ujaran", "Rerata kata", "P50 kata", "P90 kata", "Rerata karakter", "P50 karakter", "P90 karakter"], text_rows))
    lines.extend(["", "## Keterlacakan dan data yang dikeluarkan", ""])
    exclusions = report["exclusions"]
    lines.append(markdown_table(
        ["Kategori", "Jumlah"],
        [
            ["Baris annotation tidak terpetakan", str(exclusions["counts_by_reason"]["unmapped_annotation_rows"])],
            ["Baris annotation dengan nama file kosong", str(exclusions["missing_file_value_rows"])],
            ["Baris metadata tanpa annotation yang cocok", str(exclusions["metadata_without_annotation"])],
            ["Audio tanpa record manifest", str(exclusions["audio_without_merged_record"])],
            ["Kunci annotation duplikat", str(exclusions["counts_by_reason"]["duplicate_annotation_keys"])],
            ["Kunci metadata duplikat", str(exclusions["counts_by_reason"]["duplicate_metadata_keys"])],
            ["Nama berkas audio duplikat", str(exclusions["counts_by_reason"]["duplicate_audio_keys"])],
            ["Record kanonis dengan field wajib kosong", str(len(exclusions["canonical_records_missing_required_fields"]))],
            ["Sumber gagal dipetakan", str(len(exclusions["unmapped_source_failures"]))],
            ["Referensi annotation yang dipetakan ulang", str(len(exclusions["repaired_annotation_references"]))],
            ["Error pembacaan fitur audio", str(len(exclusions["split_audio_feature_errors"]))],
        ],
    ))
    if exclusions["excluded_annotation_details"]:
        lines.extend(["", "Baris annotation yang tidak masuk manifest:", ""])
        lines.append(markdown_table(
            ["Berkas", "Baris", "Alasan"],
            [[item["source_file"], str(item["row_number"]), "; ".join(item["reasons"])] for item in exclusions["excluded_annotation_details"]],
        ))
    lines.extend([
        "",
        "## Strategi split dan keterbatasan",
        "",
        f"Split memakai seed `{report['split_config'].get('seed', '—')}` dan rasio target {', '.join(f'{name} {percent(value)}' for name, value in report['split_config'].get('ratios', {}).items())}. Speaker diperlakukan sebagai unit utuh; rasio jumlah ujaran aktual dapat berbeda dari rasio target karena jumlah speaker terbatas.",
        "Pitch adalah estimasi F0 kasar dari beberapa frame audio untuk memeriksa/menyeimbangkan distribusi, bukan analisis fonetik. Durasi diambil dari header WAV pada proses split.",
        "",
        "## Input dan reproduksibilitas",
        "",
        f"- Canonical manifest: `{input_paths['canonical_manifest']}` (SHA-256 `{report['input_hashes']['canonical_manifest']}`).",
        f"- Split manifest: `{input_paths['split_manifest']}` (SHA-256 `{report['input_hashes']['split_manifest']}`).",
        f"- Merge report: `{input_paths['merge_report']}`.",
        f"- Split report: `{input_paths['split_report']}`.",
        f"- Kesesuaian hash manifest kanonis dengan input split: {'sesuai' if report['integrity']['split_input_matches_canonical'] else 'berbeda; statistik menandai input yang dipakai'}.",
        "",
    ])
    return "\n".join(lines)


def generate_statistics(
    repository_root: Path,
    canonical_manifest_path: Path,
    split_manifest_path: Path,
    merge_report_path: Path,
    split_report_path: Path,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    _, canonical_raw = read_csv(canonical_manifest_path)
    _, split_raw = read_csv(split_manifest_path)
    split_features = {
        row.get("record_id", ""): {
            field: row.get(field, "")
            for field in ("audio_duration_seconds", "estimated_pitch_median_hz", "split")
        }
        for row in split_raw
    }
    canonical_rows = [
        enrich({**row, **split_features.get(row.get("record_id", ""), {})})
        for row in canonical_raw
    ]
    split_rows = [enrich(row) for row in split_raw]
    merge_report = json.loads(merge_report_path.read_text(encoding="utf-8")) if merge_report_path.is_file() else {}
    split_report = json.loads(split_report_path.read_text(encoding="utf-8")) if split_report_path.is_file() else {}

    by_source = {source: summarize_records(group) for (source,), group in sorted(group_rows(canonical_rows, ("source_id",)).items())}
    by_split = {split: summarize_records(group) for (split,), group in sorted(group_rows(split_rows, ("split",)).items())}
    by_source_and_split = {
        (source, split): summarize_records(group)
        for (source, split), group in sorted(group_rows(split_rows, ("source_id", "split")).items())
    }
    speaker_groups = group_rows(split_rows or canonical_rows, ("source_id", "speaker_id"))
    speaker_rows = []
    for (source_id, speaker_id), group in sorted(speaker_groups.items()):
        summary = summarize_records(group)
        speaker_rows.append({
            "source_id": source_id,
            "speaker_id": speaker_id,
            "split": group[0].get("split", "") or "unassigned",
            "records": summary["records"],
            "duration_total_seconds": summary["duration_seconds"]["total"],
            "duration_p50_seconds": summary["duration_seconds"]["p50"],
            "transcript_words_p50": summary["transcript_words"]["p50"],
            "transcript_characters_p50": summary["transcript_characters"]["p50"],
            "pitch_records": summary["estimated_pitch_hz"]["count"],
            "pitch_hz_p50": summary["estimated_pitch_hz"]["p50"],
            "pitch_coverage": summary["pitch_coverage"],
        })
    source_split_for_speaker = {row["speaker_id"]: row.get("split", "") for row in split_rows}
    split_config = split_report.get("config", {})
    canonical_hash = sha256_file(canonical_manifest_path)
    split_hash = sha256_file(split_manifest_path)
    split_input_hash = split_config.get("input_manifest_sha256")
    report = {
        "schema_version": 1,
        "input_hashes": {"canonical_manifest": canonical_hash, "split_manifest": split_hash},
        "integrity": {
            "canonical_records": len(canonical_rows),
            "split_records": len(split_rows),
            "canonical_split_record_ids_match": {"missing_from_split": sorted({row.get("record_id", "") for row in canonical_rows} - {row.get("record_id", "") for row in split_rows}), "extra_in_split": sorted({row.get("record_id", "") for row in split_rows} - {row.get("record_id", "") for row in canonical_rows})},
            "split_input_matches_canonical": split_input_hash == canonical_hash if split_input_hash else None,
            "split_speaker_assignments_match_report": all(
                split_config.get("speaker_independent", False)
                and split_report.get("speaker_assignments", {}).get(speaker, {}).get("split") == split_name
                for speaker, split_name in source_split_for_speaker.items()
            ) if split_report else None,
        },
        "overall": summarize_records(canonical_rows),
        "by_source": by_source,
        "by_split": by_split,
        "by_source_and_split": {f"{source}/{split}": summary for (source, split), summary in by_source_and_split.items()},
        "speaker_count": len(speaker_rows),
        "speaker_statistics": speaker_rows,
        "exclusions": exclusion_summary(merge_report, split_report),
        "split_config": split_config,
        "split_integrity": {
            "speaker_overlap_checks": split_report.get("speaker_overlap_checks", {}),
            "audio_hash_overlap_checks": split_report.get("audio_hash_overlap_checks", {}),
            "exact_duplicate_audio_groups": len(split_report.get("duplicate_audio_groups", [])),
        },
        "input_paths": {
            "canonical_manifest": canonical_manifest_path.relative_to(repository_root).as_posix(),
            "split_manifest": split_manifest_path.relative_to(repository_root).as_posix(),
            "merge_report": "data/processed/merge_report.json",
            "split_report": "data/splits/split_report.json",
        },
    }
    return report, speaker_rows


def write_speaker_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["source_id", "speaker_id", "split", "records", "duration_total_seconds", "duration_p50_seconds", "transcript_words_p50", "transcript_characters_p50", "pitch_records", "pitch_hz_p50", "pitch_coverage"]
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--input", type=Path, default=Path("data/processed/canonical_manifest.csv"))
    parser.add_argument("--split-manifest", type=Path, default=Path("data/splits/manifest.csv"))
    parser.add_argument("--merge-report", type=Path, default=Path("data/processed/merge_report.json"))
    parser.add_argument("--split-report", type=Path, default=Path("data/splits/split_report.json"))
    parser.add_argument("--output-json", type=Path, default=Path("data/processed/dataset_statistics.json"))
    parser.add_argument("--output-markdown", type=Path, default=Path("docs/dataset_statistics.md"))
    parser.add_argument("--output-speakers", type=Path, default=Path("data/processed/speaker_statistics.csv"))
    args = parser.parse_args()
    repository_root = args.repository_root.resolve()

    def resolve(path: Path) -> Path:
        return path if path.is_absolute() else repository_root / path

    paths = {
        "canonical_manifest": resolve(args.input),
        "split_manifest": resolve(args.split_manifest),
        "merge_report": resolve(args.merge_report),
        "split_report": resolve(args.split_report),
    }
    report, speaker_rows = generate_statistics(
        repository_root,
        paths["canonical_manifest"],
        paths["split_manifest"],
        paths["merge_report"],
        paths["split_report"],
    )
    output_json = resolve(args.output_json)
    output_markdown = resolve(args.output_markdown)
    output_speakers = resolve(args.output_speakers)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_markdown.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    input_paths = {key: value.relative_to(repository_root).as_posix() for key, value in paths.items()}
    output_markdown.write_text(build_markdown(report, input_paths), encoding="utf-8")
    write_speaker_csv(output_speakers, speaker_rows)
    print(f"Statistics report: {output_markdown}")
    print(f"Statistics JSON: {output_json}")
    print(f"Speaker statistics: {output_speakers}")
    print(f"Summarized {report['overall']['records']} records across {report['overall']['speakers']} source-scoped speakers")


if __name__ == "__main__":
    main()
