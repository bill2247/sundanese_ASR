"""Source-aware field mappings for the canonical Sundanese ASR manifest."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Mapping


CANONICAL_COLUMNS = (
    "record_id",
    "source_id",
    "speaker_id",
    "speaker_local_id",
    "audio_path",
    "audio_filename",
    "annotation_audio_reference",
    "transcript",
    "language_dialect",
    "topic",
    "topic_code",
    "events",
    "duration_seconds",
    "gender",
    "age",
    "region",
    "native_status",
    "environment",
    "quality",
    "quality_note",
    "device",
    "recording_date",
    "channel",
    "bit_depth",
    "sample_rate",
    "segment_start",
    "segment_end",
    "reviewed_by",
    "metadata_speaker_raw",
    "annotation_file",
    "annotation_row",
    "metadata_file",
    "metadata_row",
)

# Each map names source columns, rather than renaming columns in source CSVs.
ANNOTATION_FIELDS = {
    "K04": {
        "audio_filename": "File",
        "transcript": "Transkripsi",
        "speaker": "Label Speaker",
        "language_dialect": "Label Bahasa",
        "topic_code": "Label Topik",
        "events": "Label Kejadian Khusus",
    },
    "K08": {
        "audio_filename": "File",
        "transcript": "Transcription",
        "speaker": "Speaker",
        "language_dialect": "Language/Dialect",
        "topic": "Topic",
        "events": "Events",
        "segment_start": "Start",
        "segment_end": "End",
        "reviewed_by": "Reviewed_By",
    },
}

METADATA_FIELDS = {
    "K04": {
        "audio_filename": "File",
        "speaker": "Speaker",
        "language_dialect": "Language/Dialect",
        "topic": "Topic",
        "duration_seconds": "Duration",
        "gender": "Gender",
        "environment": "Environment",
        "quality": "Quality",
    },
    "K08": {
        "audio_filename": "File",
        "speaker": "Speaker",
        "language_dialect": "Language/Dialect",
        "topic": "Topic",
        "duration_seconds": "Duration",
        "gender": "Gender",
        "age": "Age",
        "region": "Region",
        "native_status": "Native_Status",
        "environment": "Environment",
        "quality": "Quality",
        "quality_note": "Quality_Note",
        "device": "Device",
        "recording_date": "Recording_Date",
        "channel": "Channel",
        "bit_depth": "Bit_Depth",
        "sample_rate": "Sampling_Rate",
    },
}

SPEAKER_PREFIX = re.compile(r"^([A-Za-z]\d+)_")


def value(row: Mapping[str, str], column: str | None) -> str:
    if not column:
        return ""
    return str(row.get(column, "") or "").strip()


def first_value(*values: str) -> str:
    return next((item for item in values if item), "")


def normalize_speaker_label(raw_label: str) -> str:
    """Normalize numeric source labels (for example ``006``) to ``S06``."""
    label = raw_label.strip().upper()
    if label.isdecimal():
        return f"S{int(label):02d}"
    if re.fullmatch(r"S\d+", label):
        suffix = int(label[1:])
        return f"S{suffix:02d}"
    return label


def speaker_from_filename(filename: str) -> str:
    match = SPEAKER_PREFIX.match(Path(filename).name)
    return match.group(1).upper() if match else ""


def normalize_record(
    *,
    source_id: str,
    annotation: Mapping[str, str],
    metadata: Mapping[str, str],
    annotation_filename: str,
    annotation_row: int,
    metadata_filename: str,
    metadata_row: int,
    audio_path: str,
    resolved_audio_filename: str | None = None,
) -> dict[str, str]:
    """Map one matched source annotation/metadata/audio triple to canonical fields."""
    annotation_map = ANNOTATION_FIELDS[source_id]
    metadata_map = METADATA_FIELDS[source_id]
    annotation_filename_value = value(annotation, annotation_map.get("audio_filename"))
    filename = resolved_audio_filename or annotation_filename_value
    local_speaker = first_value(
        speaker_from_filename(filename),
        normalize_speaker_label(value(annotation, annotation_map.get("speaker"))),
        normalize_speaker_label(value(metadata, metadata_map.get("speaker"))),
    )
    record = {column: "" for column in CANONICAL_COLUMNS}
    record.update(
        {
            "record_id": f"{source_id}:{local_speaker}:{filename}",
            "source_id": source_id,
            "speaker_id": f"{source_id}:{local_speaker}" if local_speaker else "",
            "speaker_local_id": local_speaker,
            "audio_path": audio_path,
            "audio_filename": filename,
            "annotation_audio_reference": annotation_filename_value,
            "transcript": value(annotation, annotation_map.get("transcript")),
            "language_dialect": first_value(
                value(metadata, metadata_map.get("language_dialect")),
                value(annotation, annotation_map.get("language_dialect")),
            ),
            # K04 metadata has a human-readable topic while annotation has Txx.
            "topic": first_value(
                value(metadata, metadata_map.get("topic")),
                value(annotation, annotation_map.get("topic")),
            ),
            "topic_code": value(annotation, annotation_map.get("topic_code")),
            "events": value(annotation, annotation_map.get("events")),
            "metadata_speaker_raw": value(metadata, metadata_map.get("speaker")),
            "annotation_file": annotation_filename,
            "annotation_row": str(annotation_row),
            "metadata_file": metadata_filename,
            "metadata_row": str(metadata_row),
        }
    )
    for canonical_name in (
        "duration_seconds", "gender", "age", "region", "native_status",
        "environment", "quality", "quality_note", "device", "recording_date",
        "channel", "bit_depth", "sample_rate",
    ):
        record[canonical_name] = value(metadata, metadata_map.get(canonical_name))
    for canonical_name in ("segment_start", "segment_end", "reviewed_by"):
        record[canonical_name] = value(annotation, annotation_map.get(canonical_name))
    return record
