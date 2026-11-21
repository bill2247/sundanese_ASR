"""Merge source-aware corpus annotations and metadata into a canonical CSV.

Run from the repository root:

    python -m src.data.merge_datasets

The original dataset folders are read-only. Unmatched/invalid rows are written
to a JSON report instead of being silently dropped or guessed into the manifest.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .normalize_metadata import (
    ANNOTATION_FIELDS,
    CANONICAL_COLUMNS,
    METADATA_FIELDS,
    normalize_record,
    normalize_speaker_label,
    speaker_from_filename,
    value,
)


SOURCE_IDS = ("K04", "K08")


@dataclass(frozen=True)
class SourceRow:
    values: dict[str, str]
    path: Path
    row_number: int


def read_csv_rows(paths: Iterable[Path]) -> list[SourceRow]:
    output = []
    for path in sorted(paths):
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            for row_number, row in enumerate(reader, start=2):
                output.append(SourceRow(dict(row), path, row_number))
    return output


def key_for_file(value_text: str) -> str:
    return Path(value_text.replace("\\", "/")).name.strip().casefold()


def fallback_record_key(value_text: str) -> str:
    """Return a conservative speaker + utterance-number key for stale IDs."""
    stem = Path(value_text.replace("\\", "/")).stem
    parts = stem.split("_")
    if len(parts) != 3 or not parts[-1].isdecimal():
        return ""
    speaker = speaker_from_filename(value_text)
    return f"{speaker}:{int(parts[-1])}" if speaker else ""


def source_files(dataset_root: Path, source_id: str, kind: str) -> list[Path]:
    folder = dataset_root / ("annotation" if kind == "annotation" else "metadata")
    if source_id == "K08":
        candidates = [folder / ("annotation.csv" if kind == "annotation" else "metadata.csv")]
        return [path for path in candidates if path.is_file()]
    prefix = "annotation_" if kind == "annotation" else "metadata_"
    return sorted(path for path in folder.glob(f"{prefix}*.csv") if path.is_file()) if folder.exists() else []


def find_audio(dataset_root: Path) -> tuple[dict[str, list[Path]], list[Path]]:
    audio_root = dataset_root / "audio"
    paths = sorted(
        path for path in audio_root.rglob("*")
        if path.is_file() and path.suffix.casefold() == ".wav"
    ) if audio_root.exists() else []
    index: dict[str, list[Path]] = defaultdict(list)
    for path in paths:
        index[path.name.casefold()].append(path)
    return index, paths


def rows_by_file(rows: list[SourceRow], source_id: str, kind: str) -> tuple[dict[str, list[SourceRow]], list[SourceRow]]:
    mapping = ANNOTATION_FIELDS[source_id] if kind == "annotation" else METADATA_FIELDS[source_id]
    index: dict[str, list[SourceRow]] = defaultdict(list)
    missing_file = []
    for row in rows:
        filename = value(row.values, mapping.get("audio_filename"))
        if not filename:
            missing_file.append(row)
            continue
        index[key_for_file(filename)].append(row)
    return index, missing_file


def duplicate_keys(index: dict[str, list[SourceRow]]) -> list[dict[str, object]]:
    return [
        {"filename_key": key, "count": len(rows), "source_rows": [f"{row.path.name}:{row.row_number}" for row in rows]}
        for key, rows in sorted(index.items()) if len(rows) > 1
    ]


def normalize_candidate_speaker(value_text: str) -> str:
    return normalize_speaker_label(value_text) if value_text else ""


def build_source(source_id: str, repository_root: Path) -> tuple[list[dict[str, str]], dict[str, object]]:
    dataset_root = repository_root / f"dataset_{source_id}"
    annotation_paths = source_files(dataset_root, source_id, "annotation")
    metadata_paths = source_files(dataset_root, source_id, "metadata")
    annotations = read_csv_rows(annotation_paths)
    metadata = read_csv_rows(metadata_paths)
    audio_index, audio_paths = find_audio(dataset_root)
    ann_index, ann_missing_file = rows_by_file(annotations, source_id, "annotation")
    meta_index, meta_missing_file = rows_by_file(metadata, source_id, "metadata")
    meta_fallback_index: dict[str, list[SourceRow]] = defaultdict(list)
    for meta in metadata:
        metadata_filename = value(meta.values, METADATA_FIELDS[source_id].get("audio_filename"))
        fallback_key = fallback_record_key(metadata_filename)
        if fallback_key:
            meta_fallback_index[fallback_key].append(meta)

    report: dict[str, object] = {
        "source_id": source_id,
        "dataset_root": dataset_root.name,
        "annotation_files": [path.relative_to(repository_root).as_posix() for path in annotation_paths],
        "metadata_files": [path.relative_to(repository_root).as_posix() for path in metadata_paths],
        "annotation_rows": len(annotations),
        "metadata_rows": len(metadata),
        "audio_files": len(audio_paths),
        "merged_rows": 0,
        "unmapped_annotation_rows": [],
        "repaired_annotation_references": [],
        "metadata_without_annotation": [],
        "audio_without_merged_record": [],
        "duplicate_annotation_keys": duplicate_keys(ann_index),
        "duplicate_metadata_keys": duplicate_keys(meta_index),
        "duplicate_audio_keys": [
            {"filename_key": key, "paths": [p.relative_to(repository_root).as_posix() for p in paths]}
            for key, paths in sorted(audio_index.items()) if len(paths) > 1
        ],
        "missing_file_column_or_value": [],
        "speaker_label_discrepancies": [],
        "unmapped_source": [],
    }
    manifest: list[dict[str, str]] = []

    if not annotation_paths or not metadata_paths or not audio_paths:
        report["unmapped_source"].append("annotation, metadata, or audio source is missing/empty")
    if not annotations:
        report["unmapped_source"].append("no annotation rows found")
    if not metadata:
        report["unmapped_source"].append("no metadata rows found")

    for row in ann_missing_file:
        report["missing_file_column_or_value"].append({
            "source_file": row.path.relative_to(repository_root).as_posix(),
            "row_number": row.row_number,
            "kind": "annotation",
            "reason": "missing audio filename",
        })
    for row in meta_missing_file:
        report["missing_file_column_or_value"].append({
            "source_file": row.path.relative_to(repository_root).as_posix(),
            "row_number": row.row_number,
            "kind": "metadata",
            "reason": "missing audio filename",
        })

    duplicate_ann_keys = {key for key, rows in ann_index.items() if len(rows) > 1}
    duplicate_meta_keys = {key for key, rows in meta_index.items() if len(rows) > 1}
    used_audio_keys: set[str] = set()
    used_metadata_rows: set[tuple[str, int]] = set()
    for filename_key, ann_rows in sorted(ann_index.items()):
        for ann in ann_rows:
            filename = value(ann.values, ANNOTATION_FIELDS[source_id].get("audio_filename"))
            reasons = []
            if filename_key in duplicate_ann_keys:
                reasons.append("duplicate annotation filename within source")
            metadata_matches = meta_index.get(filename_key, [])
            fallback_match = False
            if not metadata_matches and filename:
                candidates = meta_fallback_index.get(fallback_record_key(filename), [])
                annotation_speaker = normalize_candidate_speaker(
                    value(ann.values, ANNOTATION_FIELDS[source_id].get("speaker"))
                )
                if len(candidates) == 1:
                    candidate = candidates[0]
                    candidate_filename = value(candidate.values, METADATA_FIELDS[source_id].get("audio_filename"))
                    candidate_speaker = normalize_candidate_speaker(
                        value(candidate.values, METADATA_FIELDS[source_id].get("speaker"))
                    )
                    filename_speaker = speaker_from_filename(filename)
                    candidate_audio = audio_index.get(key_for_file(candidate_filename), [])
                    speaker_checks = [
                        not filename_speaker or filename_speaker == speaker_from_filename(candidate_filename),
                        not annotation_speaker or annotation_speaker == speaker_from_filename(candidate_filename),
                        not candidate_speaker or candidate_speaker == speaker_from_filename(candidate_filename),
                    ]
                    if all(speaker_checks) and len(candidate_audio) == 1:
                        metadata_matches = candidates
                        fallback_match = True
                        filename = candidate_filename
                        filename_key = key_for_file(candidate_filename)
            if not metadata_matches:
                reasons.append("no matching metadata row")
            elif filename_key in duplicate_meta_keys:
                reasons.append("ambiguous duplicate metadata filename")
            audio_matches = audio_index.get(filename_key, [])
            if not audio_matches:
                reasons.append("audio file not found")
            elif len(audio_matches) > 1:
                reasons.append("ambiguous duplicate audio filename")
            transcript = value(ann.values, ANNOTATION_FIELDS[source_id].get("transcript"))
            if not transcript:
                reasons.append("missing required transcript")

            meta = metadata_matches[0] if len(metadata_matches) == 1 else None
            if meta and (meta.path.as_posix(), meta.row_number) in used_metadata_rows:
                reasons.append("metadata row already matched to another annotation")
            local_speaker = first_nonempty(
                speaker_from_filename(filename),
                normalize_candidate_speaker(value(ann.values, ANNOTATION_FIELDS[source_id].get("speaker"))),
                normalize_candidate_speaker(value(meta.values, METADATA_FIELDS[source_id].get("speaker"))) if meta else "",
            )
            if not local_speaker:
                reasons.append("missing required speaker ID")
            if reasons:
                report["unmapped_annotation_rows"].append({
                    "source_file": ann.path.relative_to(repository_root).as_posix(),
                    "row_number": ann.row_number,
                    "filename": filename,
                    "speaker_candidate": local_speaker,
                    "reasons": reasons,
                })
                continue

            assert meta is not None and len(audio_matches) == 1
            audio_path = audio_matches[0]
            used_audio_keys.add(filename_key)
            used_metadata_rows.add((meta.path.as_posix(), meta.row_number))
            if fallback_match:
                report["repaired_annotation_references"].append({
                    "source_file": ann.path.relative_to(repository_root).as_posix(),
                    "row_number": ann.row_number,
                    "annotation_filename": value(ann.values, ANNOTATION_FIELDS[source_id].get("audio_filename")),
                    "resolved_filename": filename,
                    "method": "unique speaker + utterance number match; annotation and metadata speaker labels agree",
                })
            ann_speaker = normalize_candidate_speaker(value(ann.values, ANNOTATION_FIELDS[source_id].get("speaker")))
            meta_speaker = normalize_candidate_speaker(value(meta.values, METADATA_FIELDS[source_id].get("speaker")))
            if ann_speaker and ann_speaker != local_speaker:
                report["speaker_label_discrepancies"].append({
                    "filename": filename, "field": "annotation", "raw_value": ann_speaker,
                    "filename_speaker": local_speaker,
                })
            if meta_speaker and meta_speaker != local_speaker:
                report["speaker_label_discrepancies"].append({
                    "filename": filename, "field": "metadata", "raw_value": meta_speaker,
                    "filename_speaker": local_speaker,
                })
            manifest.append(normalize_record(
                source_id=source_id,
                annotation=ann.values,
                metadata=meta.values,
                annotation_filename=ann.path.relative_to(repository_root).as_posix(),
                annotation_row=ann.row_number,
                metadata_filename=meta.path.relative_to(repository_root).as_posix(),
                metadata_row=meta.row_number,
                audio_path=audio_path.relative_to(repository_root).as_posix(),
                resolved_audio_filename=filename,
            ))

    for filename_key, meta_rows in sorted(meta_index.items()):
        for meta in meta_rows:
            if (meta.path.as_posix(), meta.row_number) not in used_metadata_rows:
                report["metadata_without_annotation"].append({
                    "source_file": meta.path.relative_to(repository_root).as_posix(),
                    "row_number": meta.row_number,
                    "filename": value(meta.values, METADATA_FIELDS[source_id].get("audio_filename")),
                })
    for filename_key, paths in sorted(audio_index.items()):
        if filename_key not in used_audio_keys:
            report["audio_without_merged_record"].extend(p.relative_to(repository_root).as_posix() for p in paths)

    report["merged_rows"] = len(manifest)
    return manifest, report


def first_nonempty(*values: str) -> str:
    return next((item for item in values if item), "")


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=CANONICAL_COLUMNS, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def merge_datasets(repository_root: Path) -> tuple[list[dict[str, str]], dict[str, object]]:
    manifests = []
    source_reports = []
    for source_id in SOURCE_IDS:
        source_manifest, report = build_source(source_id, repository_root)
        manifests.extend(source_manifest)
        source_reports.append(report)
    manifests.sort(key=lambda row: (row["source_id"], row["speaker_local_id"], row["audio_filename"].casefold()))

    record_counts = Counter(row["record_id"] for row in manifests)
    duplicate_record_ids = sorted(key for key, count in record_counts.items() if count > 1)
    missing_required = [
        {"record_id": row["record_id"], "missing_fields": [field for field in ("audio_path", "transcript", "speaker_id", "source_id") if not row.get(field)]}
        for row in manifests
        if any(not row.get(field) for field in ("audio_path", "transcript", "speaker_id", "source_id"))
    ]
    report = {
        "schema_version": 1,
        "canonical_columns": list(CANONICAL_COLUMNS),
        "source_order": list(SOURCE_IDS),
        "sources": source_reports,
        "merged_rows": len(manifests),
        "duplicate_record_ids": duplicate_record_ids,
        "records_missing_required_fields": missing_required,
        "summary": {
            "input_annotation_rows": sum(int(source["annotation_rows"]) for source in source_reports),
            "input_metadata_rows": sum(int(source["metadata_rows"]) for source in source_reports),
            "input_audio_files": sum(int(source["audio_files"]) for source in source_reports),
            "merged_rows": len(manifests),
            "unmapped_annotation_rows": sum(len(source["unmapped_annotation_rows"]) for source in source_reports),
            "repaired_annotation_references": sum(len(source["repaired_annotation_references"]) for source in source_reports),
            "metadata_without_annotation": sum(len(source["metadata_without_annotation"]) for source in source_reports),
            "audio_without_merged_record": sum(len(source["audio_without_merged_record"]) for source in source_reports),
            "duplicate_source_keys": sum(
                len(source["duplicate_annotation_keys"])
                + len(source["duplicate_metadata_keys"])
                + len(source["duplicate_audio_keys"])
                for source in source_reports
            ),
            "duplicate_record_ids": len(duplicate_record_ids),
            "records_missing_required_fields": len(missing_required),
            "speaker_label_discrepancies": sum(len(source["speaker_label_discrepancies"]) for source in source_reports),
            "unmapped_sources": [source["source_id"] for source in source_reports if source["unmapped_source"]],
        },
    }
    return manifests, report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path, default=Path("data/processed/canonical_manifest.csv"))
    parser.add_argument("--report", type=Path, default=Path("data/processed/merge_report.json"))
    args = parser.parse_args()
    repository_root = args.repository_root.resolve()
    output = args.output if args.output.is_absolute() else repository_root / args.output
    report_path = args.report if args.report.is_absolute() else repository_root / args.report
    rows, report = merge_datasets(repository_root)
    write_csv(output, rows)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = report["summary"]
    print(f"Canonical manifest: {output}")
    print(f"Merge report: {report_path}")
    print(
        "Merged {merged_rows}/{input_annotation_rows} annotations; "
        "unmapped={unmapped_annotation_rows}, duplicate IDs={duplicate_record_ids}, "
        "missing required={records_missing_required_fields}".format(**summary)
    )


if __name__ == "__main__":
    main()
