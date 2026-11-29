from __future__ import annotations
import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from ..tokenizer.normalize_transcript import get_preset, normalize_transcript
from .align_transcripts import align_characters, align_words
from .calculate_wer import ErrorStats
from .classify_errors import ScoredUtterance, classify, duration_bucket

RUNS = Path("experiments/fine_tuning/runs/full")
RESULTS = Path("experiments/error_analysis/results")
MANIFEST = Path("data/preprocessed/preprocessed_manifest.csv")
METADATA = Path("data/splits/manifest.csv")
AUDIO_REPORT = Path("data/preprocessed/audio_manifest.csv")
SPLIT = "test"
NORMALIZATION = "default"
DECODING = "greedy CTC (argmax per frame, collapse repeats, drop blank)"
EXAMPLES = 6
TOP = 30
METADATA_FIELDS = ("gender", "environment", "quality", "native_status", "region", "events", "topic", "estimated_pitch_median_hz")

class EvaluationError(ValueError):
    pass

def _read_csv(path: Path) -> List[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def _write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def canonical_environment(value: str) -> str:
    text = (value or "").strip().lower()
    if not text:
        return ""
    if "cafe" in text or "noise" in text:
        return "indoor, background noise"
    if "outdoor" in text or "luar" in text:
        return "outdoor"
    if "terbuka" in text:
        return "indoor, open room"
    if "indoor" in text or "dalam" in text:
        return "indoor, quiet"
    return text

def canonical_label(value: str) -> str:
    text = (value or "").strip().strip("[]").replace("--", "-")
    return "" if text in ("", "-") else text.lower()

def load_references(
    manifest: Path | None = None, metadata: Path | None = None, audio_report: Path | None = None
) -> Dict[str, dict]:
    manifest = MANIFEST if manifest is None else manifest
    metadata = METADATA if metadata is None else metadata
    audio_report = AUDIO_REPORT if audio_report is None else audio_report
    references: Dict[str, dict] = {}
    for row in _read_csv(manifest):
        if row["split"] != SPLIT:
            continue
        if row["record_id"] in references:
            raise EvaluationError(f"{manifest}: duplicate record_id {row['record_id']}")
        references[row["record_id"]] = dict(row)
    if not references:
        raise EvaluationError(f"{manifest}: no records in split {SPLIT!r}")
    for row in _read_csv(metadata):
        record = references.get(row["record_id"])
        if record is None:
            continue
        for name in METADATA_FIELDS:
            record[name] = row.get(name, "")
        record["environment"] = canonical_environment(record["environment"])
        for name in ("quality", "native_status", "events", "gender"):
            record[name] = canonical_label(record[name])
    for row in _read_csv(audio_report):
        record = references.get(row["record_id"])
        if record is not None:
            record["audio_issues"] = row.get("issues", "")
    return references

def reference_text(row: dict, normalization: str | None = None) -> str:
    return normalize_transcript(row["transcript_raw"], normalization or NORMALIZATION)

def train_word_counts(manifest: Path | None = None, normalization: str | None = None) -> Counter:
    manifest = MANIFEST if manifest is None else manifest
    counts: Counter = Counter()
    for row in _read_csv(manifest):
        if row["split"] == "train":
            counts.update(reference_text(row, normalization).split())
    return counts

def load_predictions(path: Path) -> Dict[str, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    predictions: Dict[str, str] = {}
    for index, row in enumerate(data["predictions"]):
        record_id = row.get("record_id", "").strip()
        if not record_id or "prediction" not in row:
            raise EvaluationError(f"{path}: entry {index} lacks record_id or prediction")
        if record_id in predictions:
            raise EvaluationError(f"{path}: duplicate prediction for {record_id}")
        predictions[record_id] = row["prediction"] or ""
    return predictions

def score(
    references: Dict[str, dict], predictions: Dict[str, str], normalization: str | None = None
) -> List[ScoredUtterance]:
    normalization = normalization or NORMALIZATION
    extra = sorted(set(predictions) - set(references))
    missing = sorted(set(references) - set(predictions))
    if extra or missing:
        raise EvaluationError(f"predictions do not match split {SPLIT!r}: {len(missing)} missing "
                              f"(e.g. {missing[:3]}), {len(extra)} unknown (e.g. {extra[:3]})")
    utterances = []
    for record_id in sorted(references):
        row = references[record_id]
        reference = reference_text(row, normalization)
        hypothesis = normalize_transcript(predictions[record_id], normalization)
        metadata = {key: value for key, value in row.items() if not key.startswith("transcript_")}
        utterances.append(ScoredUtterance(record_id, reference, hypothesis, align_words(reference, hypothesis), align_characters(reference, hypothesis), metadata))
    return utterances

def select_examples(utterances: Sequence[ScoredUtterance], count: int) -> List[ScoredUtterance]:
    # Spread from best to worst WER, with at most one perfect utterance.
    ranked = sorted(utterances, key=lambda u: (u.word_stats.rate if u.word_stats.rate is not None else 9e9, u.char_stats.rate or 0.0, u.record_id))
    if count <= 0 or not ranked:
        return []
    imperfect = [u for u in ranked if u.word_stats.errors or u.char_stats.errors]
    if len(imperfect) >= count - 1 and len(imperfect) < len(ranked):
        return [ranked[0]] + select_examples(imperfect, count - 1)
    if count >= len(ranked):
        return ranked
    if count == 1:
        return [ranked[len(ranked) // 2]]
    indices = sorted({round(index * (len(ranked) - 1) / (count - 1)) for index in range(count)})
    return [ranked[index] for index in indices]

def _pct(value: Optional[float]) -> str:
    return "n/a" if value is None else f"{value * 100:.2f}%"

def _cell(text: str) -> str:
    return (text or "∅").replace("|", "\\|")

def _table(headers: Sequence[str], rows: Sequence[Sequence]) -> str:
    if not rows:
        return f"_No {headers[0].lower()} entries._"
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    lines += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join(lines)

def render_report(metrics: dict, analysis: dict, examples: Sequence[ScoredUtterance]) -> str:
    words, chars = metrics["wer"], metrics["cer"]
    out = [
        f"# Evaluation report: {metrics['label']}", "",
        f"- Split: `{metrics['split']}` ({metrics['utterances']} utterances, "
        f"{metrics['speakers']} speakers, {metrics['duration_seconds'] / 60:.1f} min)",
        f"- Predictions: `{metrics['predictions']['path']}`",
        f"- Checkpoint: `{metrics['checkpoint']}`",
        f"- Decoding: {metrics['decoding']}",
        f"- Normalization: `{metrics['normalization']['preset']}` applied to reference and hypothesis", "",
        "## Overall", "",
        _table(["Metric", "Rate", "Errors", "Ref. units", "S", "D", "I"], [
            ["WER", _pct(words["rate"]), words["errors"], words["reference_length"],
             words["substitutions"], words["deletions"], words["insertions"]],
            ["CER", _pct(chars["rate"]), chars["errors"], chars["reference_length"],
             chars["substitutions"], chars["deletions"], chars["insertions"]],
        ]), "",
        "Corpus rates are total errors divided by total reference units (not the mean of per-utterance rates).",
    ]
    dist = analysis["per_utterance"]
    if dist["wer"].get("count"):
        out += ["", f"Per-utterance WER: mean {_pct(dist['wer']['mean'])}, median {_pct(dist['wer']['median'])}; "
                    f"{dist['wer']['perfect']} perfect, {dist['wer']['at_least_100pct']} at >=100%; "
                    f"{dist['empty_hypotheses']} empty hypotheses."]
    out += ["", "## Examples", "", _table(
        ["Record", "Speaker", "Reference", "Prediction", "WER", "CER"],
        [[f"`{u.record_id}`", u.metadata.get("speaker_id", ""), _cell(u.reference), _cell(u.hypothesis),
          _pct(u.word_stats.rate), _pct(u.char_stats.rate)] for u in examples],
    ), "", "Word alignments (S = substitution, D = deletion, I = insertion):", ""]
    for u in examples:
        out += [f"`{u.record_id}`", "", "```text", u.words.render(), "```", ""]
    w = analysis["words"]
    spans = sorted(w["error_span_types"].items(), key=lambda item: -item[1])
    out += ["## Error types", "", _table(["Error span type", "Count"], [list(item) for item in spans]), "",
            "`segmentation`: only word boundaries differ; `near_miss`: substitution within about one character "
            "per three; `other`: different word, deletion, or insertion.", ""]
    out += ["## Most frequent word substitutions", "", _table(
        ["Reference", "Prediction", "Count"],
        [[_cell(r["reference"]), _cell(r["hypothesis"]), r["count"]] for r in w["top_substitutions"][:15]]), ""]
    out += ["## Most often misrecognized reference words", "",
            f"(words occurring at least {w['min_occurrences_for_word_ranking']} times)", "", _table(
                ["Word", "Occurrences", "Errors (S+D)", "Error rate", "Train count"],
                [[r["word"], r["occurrences"], r["errors"], _pct(r["error_rate"]), r["train_count"]]
                 for r in w["most_misrecognized_words"][:15]]), ""]
    out += ["## Deleted and inserted words", "",
            _table(["Deleted word", "Count"], [[r["word"], r["count"]] for r in w["top_deletions"][:10]]), "",
            _table(["Inserted word", "Count"], [[r["word"], r["count"]] for r in w["top_insertions"][:10]]), ""]
    out += ["## Effect of word frequency in the training set", "", _table(
        ["Train frequency", "Ref. tokens", "Distinct words", "Token error rate (S+D)"],
        [[r["bucket"], r["reference_tokens"], r["distinct_words"], _pct(r["token_error_rate"])]
         for r in w["word_frequency_effect"]]), ""]
    out += ["## Character confusions", "", _table(
        ["Reference char", "Predicted char", "Count"],
        [[r["reference"], r["hypothesis"], r["count"]] for r in w["character_confusions"][:15]]), ""]
    titles = {
        "speaker": "By speaker", "source": "By source corpus", "gender": "By gender",
        "duration": "By utterance duration", "recording_quality": "By annotated recording quality",
        "environment": "By recording environment", "audio_issues": "By preprocessing audio issue",
        "native_status": "By native status", "events": "By annotated events", "topic": "By topic",
    }
    order = {label: i for i, label in enumerate(("<3 s", "3-6 s", "6-10 s", ">=10 s", "unknown"))}
    for name, rows in analysis["breakdowns"].items():
        if len(rows) < 2 and name not in ("speaker", "duration"):
            continue
        if name == "duration":
            rows = sorted(rows, key=lambda r: order.get(r["group"], 99))
        out += [f"## {titles[name]}", "", _table(
            ["Group", "Utts", "Speakers", "Ref. words", "WER", "CER", "S", "D", "I"],
            [[r["group"], r["utterances"], r["speakers"], r["reference_words"], _pct(r["wer"]), _pct(r["cer"]),
              r["substitutions"], r["deletions"], r["insertions"]] for r in rows]), ""]
    out += ["## Caveats", "",
            "- Groups with few utterances or a single speaker confound the grouping factor with speaker identity.",
            "- Recording quality and environment labels are inconsistent across sources and were mapped to coarse "
            "categories.", ""]
    return "\n".join(out)

def write_outputs(output: Path, metrics: dict, analysis: dict, utterances: Sequence[ScoredUtterance]) -> None:
    output.mkdir(parents=True, exist_ok=True)
    _write_json(output / "metrics.json", metrics)
    _write_json(output / "error_analysis.json", analysis)
    fields = ["record_id", "speaker_id", "source_id", "duration_seconds", "duration_bucket", "gender", "quality",
              "environment", "audio_issues", "reference", "prediction", "reference_words", "wer", "cer",
              "substitutions", "deletions", "insertions", "word_errors", "char_errors"]
    with (output / "per_utterance.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for u in utterances:
            w, c = u.word_stats, u.char_stats
            writer.writerow({
                **{name: u.metadata.get(name, "") for name in fields[:9]},
                "duration_bucket": duration_bucket(float(u.metadata["duration_seconds"])),
                "reference": u.reference, "prediction": u.hypothesis, "reference_words": w.reference_length,
                "wer": "" if w.rate is None else f"{w.rate:.6f}", "cer": "" if c.rate is None else f"{c.rate:.6f}",
                "substitutions": w.substitutions, "deletions": w.deletions, "insertions": w.insertions,
                "word_errors": w.errors, "char_errors": c.errors,
            })
    with (output / "alignments.jsonl").open("w", encoding="utf-8") as stream:
        for u in utterances:
            stream.write(json.dumps({"record_id": u.record_id, "speaker_id": u.metadata.get("speaker_id"),
                                    "reference": u.reference, "prediction": u.hypothesis,
                                    "words": u.words.to_rows(), "characters": u.characters.to_rows()},
                                    ensure_ascii=False) + "\n")
    (output / "report.md").write_text(render_report(metrics, analysis, select_examples(utterances, EXAMPLES)), encoding="utf-8")

def evaluate(
    predictions_path: Path, references: Dict[str, dict], train_counts: Counter, *,
    manifest: Path | None = None, output: Path | None = None, normalization: str | None = None,
    checkpoint_label: str | None = None,
) -> dict:
    manifest = MANIFEST if manifest is None else manifest
    output = RESULTS if output is None else output
    normalization = normalization or NORMALIZATION
    run = predictions_path.parent
    utterances = score(references, load_predictions(predictions_path), normalization)
    words, chars = ErrorStats(), ErrorStats()
    for u in utterances:
        words.add(u.words)
        chars.add(u.characters)
    metrics = {
        "label": run.name,
        "split": SPLIT,
        "utterances": len(utterances),
        "speakers": len({u.metadata["speaker_id"] for u in utterances}),
        "duration_seconds": round(sum(float(u.metadata["duration_seconds"]) for u in utterances), 3),
        "wer": words.to_dict(),
        "cer": chars.to_dict(),
        "normalization": {"preset": normalization, "config": get_preset(normalization).to_dict()},
        "decoding": DECODING,
        "checkpoint": checkpoint_label or (run / "best").as_posix(),
        "predictions": {"path": predictions_path.as_posix(), "sha256": _sha256(predictions_path)},
        "manifest": {"path": manifest.as_posix(), "sha256": _sha256(manifest)},
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
    }
    write_outputs(output / f"{run.name}-{SPLIT}", metrics, classify(utterances, train_counts, TOP), utterances)
    return metrics

def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate ASR predictions against the test split")
    parser.add_argument("--predictions", type=Path, help="evaluate one test.json")
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--metadata", type=Path, default=METADATA)
    parser.add_argument("--audio-report", type=Path, default=AUDIO_REPORT)
    parser.add_argument("--output", type=Path, default=RESULTS)
    opts = parser.parse_args()
    files = [opts.predictions] if opts.predictions else sorted(RUNS.glob(f"*/{SPLIT}.json"))
    if not files:
        parser.exit(1, f"No {SPLIT}.json found under {RUNS}; run src.training.train --test first\n")
    try:
        references = load_references(opts.manifest, opts.metadata, opts.audio_report)
        train_counts = train_word_counts(opts.manifest)
        for path in files:
            metrics = evaluate(path, references, train_counts, manifest=opts.manifest, output=opts.output)
            print(json.dumps({"run": metrics["label"], "utterances": metrics["utterances"],
                              "wer": metrics["wer"]["rate"], "cer": metrics["cer"]["rate"]}))
    except (EvaluationError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
