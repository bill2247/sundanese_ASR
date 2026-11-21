"""Inspect corpus layouts and write a reproducible dataset inventory report.

Run from the repository root:

    python -m src.data.inventory_sources

The inventory is read-only with respect to source datasets. CSV source columns
are mapped in the report; source files are never rewritten or renamed.
"""

from __future__ import annotations

import argparse
import csv
import re
import wave
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


CANONICAL_FIELD_MAP = {
    "audio_file": {
        "K04": "File",
        "K08": "File",
    },
    "transcript": {
        "K04": "Transkripsi",
        "K08": "Transcription",
    },
    "speaker_id": {
        "K04": "Label Speaker (annotation); Speaker (metadata), cross-check against File prefix",
        "K08": "Speaker (annotation and metadata), cross-check against File prefix",
    },
    "language": {
        "K04": "Label Bahasa (annotation); Language/Dialect (metadata)",
        "K08": "Language/Dialect",
    },
    "topic": {
        "K04": "Label Topik (annotation); Topic (metadata)",
        "K08": "Topic",
    },
    "events": {
        "K04": "Label Kejadian Khusus",
        "K08": "Events",
    },
}

LICENSE_NAME_PATTERN = re.compile(r"^(license|licence|copying|notice|attribution)(\.|$)", re.I)


@dataclass
class CsvInventory:
    path: Path
    row_count: int
    columns: list[str]
    examples: list[dict[str, str]]
    rows: list[dict[str, str]]


def read_csv(path: Path) -> CsvInventory:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        columns = list(reader.fieldnames or [])
        rows = list(reader)
    return CsvInventory(path, len(rows), columns, rows[:3], rows)


def collect_csv(paths: Iterable[Path]) -> list[CsvInventory]:
    return [read_csv(path) for path in sorted(paths)]


def speaker_from_filename(filename: str) -> str | None:
    match = re.match(r"^([A-Za-z]\d+)_", filename)
    return match.group(1).upper() if match else None


def normalize_speaker_label(value: str) -> str:
    """Normalize numeric speaker labels such as ``006`` to ``S06`` for audit only."""
    value = value.strip().upper()
    if value.isdecimal():
        return f"S{int(value):02d}"
    return value


def format_examples(inventories: list[CsvInventory]) -> str:
    examples = []
    for inventory in inventories:
        file_column = next((c for c in inventory.columns if c.casefold() == "file"), None)
        if file_column:
            examples.extend(str(row.get(file_column, "")) for row in inventory.examples)
    unique = list(dict.fromkeys(example for example in examples if example))
    return ", ".join(f"`{item}`" for item in unique[:6]) or "(tidak tersedia)"


def audio_inventory(audio_root: Path) -> dict:
    paths = sorted(
        path for path in audio_root.rglob("*")
        if path.is_file() and path.suffix.casefold() == ".wav"
    ) if audio_root.exists() else []
    extension_counts = Counter(path.suffix for path in paths)
    speakers = Counter(speaker_from_filename(path.name) or "(tidak terdeteksi)" for path in paths)
    layouts = Counter(path.parent.relative_to(audio_root).as_posix() for path in paths)
    wav_properties: Counter[tuple[int, int, int]] = Counter()
    unreadable: list[str] = []

    for path in paths:
        try:
            with wave.open(str(path), "rb") as wav:
                wav_properties[(wav.getframerate(), wav.getnchannels(), wav.getsampwidth() * 8)] += 1
        except (wave.Error, EOFError, OSError):
            unreadable.append(path.relative_to(audio_root.parent).as_posix())

    return {
        "paths": paths,
        "extension_counts": extension_counts,
        "speakers": speakers,
        "layouts": layouts,
        "wav_properties": wav_properties,
        "unreadable": unreadable,
    }


def field_values(inventories: list[CsvInventory], column: str) -> set[str]:
    values: set[str] = set()
    for inventory in inventories:
        actual = next((name for name in inventory.columns if name.casefold() == column.casefold()), None)
        if actual:
            values.update(str(row.get(actual, "")).strip() for row in inventory.rows if row.get(actual))
    return values


def file_references(inventories: list[CsvInventory]) -> set[str]:
    refs: set[str] = set()
    for inventory in inventories:
        actual = next((name for name in inventory.columns if name.casefold() == "file"), None)
        if actual:
            refs.update(Path(str(row[actual]).replace("\\", "/")).name for row in inventory.rows if row.get(actual))
    return refs


def reference_counter(inventories: list[CsvInventory]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for inventory in inventories:
        actual = next((name for name in inventory.columns if name.casefold() == "file"), None)
        if actual:
            counts.update(
                Path(str(row[actual]).replace("\\", "/")).name
                for row in inventory.rows
                if row.get(actual)
            )
    return counts


def speaker_mismatches(inventories: list[CsvInventory], column: str) -> list[str]:
    mismatches = []
    for inventory in inventories:
        file_column = next((name for name in inventory.columns if name.casefold() == "file"), None)
        speaker_column = next((name for name in inventory.columns if name.casefold() == column.casefold()), None)
        if not file_column or not speaker_column:
            continue
        for row_number, row in enumerate(inventory.rows, start=2):
            filename_speaker = speaker_from_filename(Path(row[file_column]).name)
            row_speaker = normalize_speaker_label(str(row.get(speaker_column, "")))
            if filename_speaker and row_speaker and filename_speaker != row_speaker:
                mismatches.append(f"{inventory.path.name}:{row_number} ({row_speaker} != {filename_speaker})")
    return mismatches


def speaker_aliases(inventories: list[CsvInventory], column: str) -> list[tuple[str, str]]:
    aliases = set()
    for inventory in inventories:
        file_column = next((name for name in inventory.columns if name.casefold() == "file"), None)
        speaker_column = next((name for name in inventory.columns if name.casefold() == column.casefold()), None)
        if not file_column or not speaker_column:
            continue
        for row in inventory.rows:
            prefix = speaker_from_filename(Path(row[file_column]).name)
            raw_label = str(row.get(speaker_column, "")).strip()
            if prefix and raw_label and raw_label.upper() != prefix:
                aliases.add((raw_label, prefix))
    return sorted(aliases)


def list_source_attributions(dataset_root: Path) -> list[str]:
    matches = []
    for path in dataset_root.rglob("*"):
        if path.is_file() and LICENSE_NAME_PATTERN.match(path.name):
            matches.append(path.relative_to(dataset_root).as_posix())
    return sorted(matches)


def markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    lines.extend("| " + " | ".join(row) + " |" for row in rows)
    return "\n".join(lines)


def inspect_dataset(dataset_root: Path, source_id: str) -> tuple[str, int]:
    annotation_dir = dataset_root / "annotation"
    metadata_dir = dataset_root / "metadata"
    audio_root = dataset_root / "audio"
    annotations = collect_csv(annotation_dir.glob("*.csv")) if annotation_dir.exists() else []
    metadata = collect_csv(metadata_dir.glob("*.csv")) if metadata_dir.exists() else []
    audio = audio_inventory(audio_root)
    audio_names = {path.name.casefold() for path in audio["paths"]}
    ann_refs = file_references(annotations)
    meta_refs = file_references(metadata)
    ann_counts = reference_counter(annotations)
    meta_counts = reference_counter(metadata)
    missing_ann = sorted(ref for ref in ann_refs if ref.casefold() not in audio_names)
    missing_meta = sorted(ref for ref in meta_refs if ref.casefold() not in audio_names)
    audio_unreferenced_ann = sorted(path.name for path in audio["paths"] if path.name.casefold() not in {ref.casefold() for ref in ann_refs})
    audio_unreferenced_meta = sorted(path.name for path in audio["paths"] if path.name.casefold() not in {ref.casefold() for ref in meta_refs})
    duplicate_ann = sorted((name, count) for name, count in ann_counts.items() if count > 1)
    duplicate_meta = sorted((name, count) for name, count in meta_counts.items() if count > 1)
    ann_speaker_mismatches = speaker_mismatches(annotations, "Label Speaker") or speaker_mismatches(annotations, "Speaker")
    meta_speaker_mismatches = speaker_mismatches(metadata, "Speaker")
    meta_speaker_aliases = speaker_aliases(metadata, "Speaker")
    speakers_in_annotation = field_values(annotations, "Label Speaker") or field_values(annotations, "Speaker")
    speakers_in_metadata = field_values(metadata, "Speaker")
    attributions = list_source_attributions(dataset_root)

    dataset_label = dataset_root.name
    audio_label = f"{dataset_label}/audio"
    lines = [f"## {source_id}", "", f"Root: `{dataset_label}`", ""]
    lines.append("### Struktur sumber")
    lines.append("")
    lines.append(f"- Direktori audio: `{audio_label}`; susunan subfolder: {', '.join(f'`{k}` ({v} WAV)' for k, v in sorted(audio['layouts'].items())) or '(tidak ditemukan)' }.")
    lines.append(f"- Berkas annotation: {len(annotations)} CSV, {sum(item.row_count for item in annotations)} baris.")
    lines.append(f"- Berkas metadata: {len(metadata)} CSV, {sum(item.row_count for item in metadata)} baris.")
    lines.append(f"- Audio WAV: {len(audio['paths'])} berkas; ekstensi: {', '.join(f'`{ext}` ({count})' for ext, count in sorted(audio['extension_counts'].items())) or '(tidak ditemukan)'}.")
    lines.append(f"- Contoh nama audio: {format_examples(annotations or metadata)}.")
    lines.append(f"- ID speaker dari prefix nama file: {', '.join(f'`{speaker}` ({count})' for speaker, count in sorted(audio['speakers'].items())) or '(tidak ditemukan)'}.")
    lines.append(f"- Nilai kolom speaker pada annotation: {', '.join(f'`{item}`' for item in sorted(speakers_in_annotation)) or '(kolom tidak ditemukan)'}.")
    lines.append(f"- Nilai kolom speaker pada metadata: {', '.join(f'`{item}`' for item in sorted(speakers_in_metadata)) or '(kolom tidak ditemukan)'}.")
    lines.append("")

    lines.append("### Skema CSV aktual")
    lines.append("")
    csv_rows = []
    for kind, inventories in (("Annotation", annotations), ("Metadata", metadata)):
        if not inventories:
            csv_rows.append([kind, "(tidak ditemukan)", "0", "(tidak ditemukan)"])
        for inventory in inventories:
            csv_rows.append([
                kind,
                f"`{inventory.path.relative_to(dataset_root).as_posix()}`",
                str(inventory.row_count),
                ", ".join(f"`{column}`" for column in inventory.columns) or "(tanpa header)",
            ])
    lines.append(markdown_table(["Jenis", "Berkas", "Record", "Kolom"], csv_rows))
    lines.append("")

    lines.append("### Format WAV yang terbaca")
    lines.append("")
    wav_rows = [
        [f"{rate} Hz", str(channels), f"{bits}-bit", str(count)]
        for (rate, channels, bits), count in sorted(audio["wav_properties"].items())
    ]
    lines.append(markdown_table(["Sample rate", "Kanal", "Bit depth", "Jumlah"], wav_rows or [["(tidak diketahui)", "-", "-", "0"]]))
    if audio["unreadable"]:
        lines.append("")
        lines.append(f"WAV yang gagal dibaca header-nya ({len(audio['unreadable'])}): " + ", ".join(f"`{name}`" for name in audio["unreadable"][:20]) + (" …" if len(audio["unreadable"]) > 20 else ""))
    lines.append("")

    lines.append("### Pemeriksaan referensi dan atribusi")
    lines.append("")
    lines.append(f"- Referensi annotation tanpa berkas audio yang cocok: {len(missing_ann)}" + (f" ({', '.join(f'`{name}`' for name in missing_ann[:20])})" if missing_ann else " (tidak ada)."))
    lines.append(f"- Referensi metadata tanpa berkas audio yang cocok: {len(missing_meta)}" + (f" ({', '.join(f'`{name}`' for name in missing_meta[:20])})" if missing_meta else " (tidak ada)."))
    lines.append(f"- Audio tanpa record annotation/metadata: {len(audio_unreferenced_ann)} / {len(audio_unreferenced_meta)}.")
    lines.append(f"- Referensi duplikat annotation/metadata: {len(duplicate_ann)} / {len(duplicate_meta)} nama file.")
    lines.append(f"- Record dengan speaker berbeda dari prefix file (annotation/metadata): {len(ann_speaker_mismatches)} / {len(meta_speaker_mismatches)}.")
    if ann_speaker_mismatches or meta_speaker_mismatches:
        samples = (ann_speaker_mismatches + meta_speaker_mismatches)[:20]
        lines.append("  Contoh: " + ", ".join(f"`{sample}`" for sample in samples) + (" …" if len(ann_speaker_mismatches) + len(meta_speaker_mismatches) > 20 else ""))
    if meta_speaker_aliases:
        lines.append("- Variasi label speaker metadata yang selaras dengan prefix file: " + ", ".join(f"`{raw}` → `{prefix}`" for raw, prefix in meta_speaker_aliases) + ".")
    lines.append(f"- Berkas lisensi/atribusi dengan nama standar: {', '.join(f'`{name}`' for name in attributions) if attributions else 'tidak ditemukan; sumber/izin perlu dikonfirmasi kepada pemilik dataset.'}")
    lines.append("")
    return "\n".join(lines), len(audio["paths"])


def build_report(repository_root: Path) -> str:
    sections = [
        "# Inventaris Dataset Sundanese ASR",
        "",
        "Laporan ini dihasilkan oleh `src/data/inventory_sources.py`. Sumber dataset dibaca tanpa mengubah berkasnya. Jalankan ulang setelah dataset baru ditambahkan:",
        "",
        "```bash",
        "python -m src.data.inventory_sources",
        "```",
        "",
        "## Pemetaan field ke skema kanonis",
        "",
        "Pemetaan berikut mendokumentasikan arti field sumber untuk integrasi berikutnya. Nilai sumber tetap dipertahankan; normalisasi dan penggabungan record dikerjakan pada PBI terpisah.",
        "",
        markdown_table(
            ["Field kanonis", "K04", "K08"],
            [[field, mapping["K04"], mapping["K08"]] for field, mapping in CANONICAL_FIELD_MAP.items()],
        ),
        "",
        "ID speaker sebaiknya diturunkan atau diverifikasi dari prefix `File`, lalu dibandingkan dengan label speaker metadata. Nilai metadata K04 tidak selalu memakai ejaan prefix yang sama (misalnya `006`, `8`, atau `9`); jangan menggabungkan speaker lintas sumber hanya berdasarkan nilai mentah tersebut.",
        "",
        "## Inventaris per sumber",
        "",
    ]
    found = []
    total = 0
    for source_id in ("K04", "K08"):
        dataset_root = repository_root / f"dataset_{source_id}"
        if not dataset_root.exists():
            sections.extend([f"## {source_id}", "", f"Dataset belum tersedia pada `{dataset_root.as_posix()}`. Inventaris akan mencatatnya setelah direktori ditambahkan.", ""])
            continue
        section, audio_count = inspect_dataset(dataset_root, source_id)
        found.append(source_id)
        total += audio_count
        sections.extend([section, ""])
    sections.extend([
        "## Catatan integrasi",
        "",
        "- K04 memakai beberapa CSV annotation/metadata per speaker dengan kolom seperti `Transkripsi`, `Label Speaker`, dan `Label Kejadian Khusus`.",
        "- K08 memakai `annotation/annotation.csv` dan `metadata/metadata.csv`; annotation memakai `Transcription`, `Speaker`, `Events`, serta field review/segmen, sementara metadata memuat atribut penutur dan rekaman tambahan.",
        "- Keduanya menyimpan audio WAV di subfolder berdasarkan speaker, tetapi ejaan ekstensi dan skema CSV perlu diperlakukan sesuai sumber.",
        "- Inventaris ini hanya melaporkan bentuk aktual. Adapter untuk memuat kolom dan path ke skema kanonis harus tetap source-aware dan tidak menulis balik ke dataset.",
        "",
    ])
    return "\n".join(sections)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path, default=None, help="Output report (default: docs/dataset_inventory.md)")
    args = parser.parse_args()
    repository_root = args.repository_root.resolve()
    output = args.output or (repository_root / "docs" / "dataset_inventory.md")
    if not output.is_absolute():
        output = repository_root / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(build_report(repository_root), encoding="utf-8")
    print(f"Wrote dataset inventory: {output}")


if __name__ == "__main__":
    main()
