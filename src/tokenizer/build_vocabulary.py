"""
[PAD]  0    padding **and the CTC blank** (set ``pad_token_id = 0``)
[UNK]  1    any character not in the vocabulary
``|``  2    word delimiter, replaces the space between words
a..z…  3..  characters seen in training, sorted by code point
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from .normalize_transcript import get_preset


PAD_TOKEN = "[PAD]"
UNK_TOKEN = "[UNK]"
WORD_DELIMITER = "|"
SPECIAL_TOKENS = (PAD_TOKEN, UNK_TOKEN, WORD_DELIMITER)
TEXT_COLUMN = "transcript_normalized"

# wav2vec 2.0 feature encoder (7 conv layers) at 16 kHz -> ~49.9 frames/s.
WAV2VEC2_CONV_KERNELS = (10, 3, 3, 3, 3, 2, 2)
WAV2VEC2_CONV_STRIDES = (5, 2, 2, 2, 2, 2, 2)


def wav2vec2_num_frames(num_samples: int) -> int:
    length = num_samples
    for kernel, stride in zip(WAV2VEC2_CONV_KERNELS, WAV2VEC2_CONV_STRIDES):
        length = (length - kernel) // stride + 1
        if length <= 0:
            return 0
    return length


def ctc_min_frames(labels: list[int]) -> int:
    repeats = sum(1 for left, right in zip(labels, labels[1:]) if left == right)
    return len(labels) + repeats


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = [dict(row) for row in csv.DictReader(stream)]
    if rows and not {"split", TEXT_COLUMN} <= set(rows[0]):
        raise ValueError(f"{path} needs columns 'split' and '{TEXT_COLUMN}'")
    return rows


def count_characters(texts: list[str]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for text in texts:
        counts.update(text.replace(" ", ""))
    return counts


def build_vocab(train_texts: list[str], min_count: int = 1) -> dict[str, int]:
    counts = count_characters(train_texts)
    reserved = [token for token in SPECIAL_TOKENS if token in counts]
    if reserved:
        raise ValueError(f"training text contains reserved token characters: {reserved}")
    characters = sorted(char for char, count in counts.items() if count >= min_count)
    tokens = list(SPECIAL_TOKENS) + characters
    return {token: index for index, token in enumerate(tokens)}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_vocabulary(
    manifest_path: Path,
    output_dir: Path,
    min_count: int = 1,
    normalization_preset: str = "default",
) -> dict[str, Any]:
    from .tokenizer import CTCTokenizer

    get_preset(normalization_preset)
    rows = read_rows(manifest_path)
    train_texts = [row[TEXT_COLUMN] for row in rows if row["split"] == "train"]
    if not train_texts:
        raise ValueError(f"no training rows in {manifest_path}")
    vocab = build_vocab(train_texts, min_count)
    tokenizer = CTCTokenizer(vocab, normalization_preset=normalization_preset)

    train_counts = count_characters(train_texts)
    coverage: dict[str, Any] = {}
    ctc_violations: list[dict[str, Any]] = []
    for split in sorted({row["split"] for row in rows}):
        split_rows = [row for row in rows if row["split"] == split]
        counts = count_characters([row[TEXT_COLUMN] for row in split_rows])
        unknown = {char: count for char, count in sorted(counts.items()) if char not in vocab}
        total = sum(counts.values())
        coverage[split] = {
            "utterances": len(split_rows),
            "characters": total,
            "unknown_characters": unknown,
            "unknown_rate": round(sum(unknown.values()) / total, 6) if total else 0.0,
            "roundtrip_failures": 0,
        }
        for row in split_rows:
            text = row[TEXT_COLUMN]
            labels = tokenizer.encode(text)
            if not unknown and tokenizer.decode(labels) != text:
                coverage[split]["roundtrip_failures"] += 1
            if row.get("duration_seconds"):
                frames = wav2vec2_num_frames(round(float(row["duration_seconds"]) * 16000))
                needed = ctc_min_frames(labels)
                if needed > frames:
                    ctc_violations.append({"record_id": row.get("record_id", ""), "split": split, "frames": frames, "min_frames_needed": needed})

    output_dir.mkdir(parents=True, exist_ok=True)
    tokenizer.save(output_dir, extra={
        "source_manifest": manifest_path.as_posix(),
        "source_manifest_sha256": _sha256(manifest_path),
        "source_split": "train",
        "min_count": min_count,
    })
    report = {
        "vocab_size": len(vocab),
        "special_tokens": {"pad_and_ctc_blank": PAD_TOKEN, "unk": UNK_TOKEN, "word_delimiter": WORD_DELIMITER},
        "train_utterances": len(train_texts),
        "train_character_counts": dict(sorted(train_counts.items())),
        "dropped_by_min_count": {c: n for c, n in sorted(train_counts.items()) if n < min_count},
        "coverage": coverage,
        "ctc_length_check": {
            "frame_rate_note": "wav2vec 2.0 conv encoder, 16 kHz input (~49.9 frames/s)",
            "violations": ctc_violations,
        },
    }
    with (output_dir / "vocabulary_report.json").open("w", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the CTC character vocabulary from the training split.")
    parser.add_argument("--manifest", type=Path, default=Path("data/preprocessed/preprocessed_manifest.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/tokenizer"))
    parser.add_argument("--min-count", type=int, default=1)
    parser.add_argument("--normalization-preset", default="default",
                        help="preset the transcripts were normalized with; stored so inference normalizes the same way")
    args = parser.parse_args()
    report = build_vocabulary(args.manifest, args.output_dir, args.min_count, args.normalization_preset)
    summary = {
        "vocab_size": report["vocab_size"],
        "coverage": {split: {k: v[k] for k in ("utterances", "unknown_characters", "roundtrip_failures")} for split, v in report["coverage"].items()},
        "ctc_length_violations": len(report["ctc_length_check"]["violations"]),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
