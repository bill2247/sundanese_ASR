from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from statistics import median
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from .align_transcripts import CORRECT, DELETION, INSERTION, SUBSTITUTION, Alignment, align
from .calculate_wer import ErrorStats

# Word error spans: "segmentation" (only word boundaries differ), "near_miss" (one substitution
# within NEAR_MISS_RATIO character distance), "other" (different word, deletion, insertion).

NEAR_MISS_RATIO = 0.34
DURATION_BINS: Tuple[Tuple[float, float, str], ...] = (
    (0.0, 3.0, "<3 s"),
    (3.0, 6.0, "3-6 s"),
    (6.0, 10.0, "6-10 s"),
    (10.0, float("inf"), ">=10 s"),
)
FREQUENCY_BINS: Tuple[Tuple[int, int, str], ...] = (
    (0, 0, "unseen in train (0)"),
    (1, 2, "rare (1-2)"),
    (3, 9, "uncommon (3-9)"),
    (10, 10 ** 9, "common (>=10)"),
)

@dataclass
class ScoredUtterance:
    record_id: str
    reference: str
    hypothesis: str
    words: Alignment
    characters: Alignment
    metadata: Dict[str, str] = field(default_factory=dict)

    @property
    def word_stats(self) -> ErrorStats:
        return ErrorStats().add(self.words)

    @property
    def char_stats(self) -> ErrorStats:
        return ErrorStats().add(self.characters)

def duration_bucket(seconds: Optional[float]) -> str:
    if seconds is None:
        return "unknown"
    for low, high, label in DURATION_BINS:
        if low <= seconds < high:
            return label
    return "unknown"

def frequency_bucket(count: int) -> str:
    for low, high, label in FREQUENCY_BINS:
        if low <= count <= high:
            return label
    return "unknown"

def _char_distance_ratio(reference: str, hypothesis: str) -> float:
    return align(list(reference), list(hypothesis)).errors / max(len(reference), 1)

def _span(kind: str, pairs: list) -> dict:
    return {
        "type": kind,
        "reference": " ".join(p.ref for p in pairs if p.ref is not None),
        "hypothesis": " ".join(p.hyp for p in pairs if p.hyp is not None),
        "ops": "".join(p.op for p in pairs),
    }

def _is_segmentation(pairs: list) -> bool:
    refs = [p.ref for p in pairs if p.ref is not None]
    hyps = [p.hyp for p in pairs if p.hyp is not None]
    return len(pairs) >= 2 and bool(refs) and bool(hyps) and "".join(refs) == "".join(hyps)

def _classify_run(run: list) -> List[dict]:
    spans, other, index = [], [], 0
    while index < len(run):
        end = next((stop for stop in range(len(run), index + 1, -1) if _is_segmentation(run[index:stop])), None)
        pair = run[index]
        if end is not None:
            kind, taken = "segmentation", run[index:end]
        elif pair.op == SUBSTITUTION and _char_distance_ratio(pair.ref, pair.hyp) <= NEAR_MISS_RATIO:
            kind, taken = "near_miss", [pair]
        else:
            other.append(pair)
            index += 1
            continue
        if other:
            spans.append(_span("other", other))
            other = []
        spans.append(_span(kind, taken))
        index += len(taken)
    if other:
        spans.append(_span("other", other))
    return spans

def error_spans(alignment: Alignment) -> List[dict]:
    """Group consecutive non-correct word pairs into typed error spans."""
    spans, current = [], []
    for pair in alignment.pairs + [None]:
        if pair is not None and pair.op != CORRECT:
            current.append(pair)
        elif current:
            spans.extend(_classify_run(current))
            current = []
    return spans

def breakdown(
    utterances: Iterable[ScoredUtterance], key: Callable[[ScoredUtterance], str]
) -> List[dict]:
    words: Dict[str, ErrorStats] = defaultdict(ErrorStats)
    chars: Dict[str, ErrorStats] = defaultdict(ErrorStats)
    speakers: Dict[str, set] = defaultdict(set)
    seconds: Dict[str, float] = defaultdict(float)
    for utterance in utterances:
        group = key(utterance) or "unknown"
        words[group].add(utterance.words)
        chars[group].add(utterance.characters)
        speakers[group].add(utterance.metadata.get("speaker_id", ""))
        seconds[group] += _float(utterance.metadata.get("duration_seconds")) or 0.0
    rows = []
    for group in words:
        w, c = words[group], chars[group]
        rows.append({
            "group": group,
            "utterances": w.utterances,
            "speakers": len(speakers[group] - {""}),
            "duration_seconds": round(seconds[group], 3),
            "reference_words": w.reference_length,
            "wer": w.rate,
            "cer": c.rate,
            "substitutions": w.substitutions,
            "deletions": w.deletions,
            "insertions": w.insertions,
        })
    return sorted(rows, key=lambda row: (-(row["wer"] or 0.0), row["group"]))

def _float(value) -> Optional[float]:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

METADATA_GROUPS: Dict[str, Callable[[ScoredUtterance], str]] = {
    "speaker": lambda u: u.metadata.get("speaker_id", ""),
    "source": lambda u: u.metadata.get("source_id", ""),
    "gender": lambda u: u.metadata.get("gender", ""),
    "duration": lambda u: duration_bucket(_float(u.metadata.get("duration_seconds"))),
    "recording_quality": lambda u: u.metadata.get("quality", ""),
    "environment": lambda u: u.metadata.get("environment", ""),
    "audio_issues": lambda u: u.metadata.get("audio_issues") or "none",
    "native_status": lambda u: u.metadata.get("native_status", ""),
    "events": lambda u: u.metadata.get("events", ""),
    "topic": lambda u: u.metadata.get("topic", ""),
}

def word_level_summary(
    utterances: Sequence[ScoredUtterance], train_counts: Optional[Counter] = None,
    top: int = 30, min_occurrences: int = 3,
) -> dict:
    substitutions, deletions, insertions = Counter(), Counter(), Counter()
    occurrences, missed = Counter(), Counter()
    char_confusions, char_deleted, char_inserted = Counter(), Counter(), Counter()
    span_types, span_examples = Counter(), defaultdict(list)
    frequency_stats: Dict[str, ErrorStats] = defaultdict(ErrorStats)
    frequency_tokens: Dict[str, Counter] = defaultdict(Counter)

    for utterance in utterances:
        for pair in utterance.words.pairs:
            if pair.ref is not None:
                occurrences[pair.ref] += 1
                if pair.op != CORRECT:
                    missed[pair.ref] += 1
            if pair.op == SUBSTITUTION:
                substitutions[(pair.ref, pair.hyp)] += 1
            elif pair.op == DELETION:
                deletions[pair.ref] += 1
            elif pair.op == INSERTION:
                insertions[pair.hyp] += 1
            if train_counts is not None and pair.ref is not None:
                bucket = frequency_bucket(train_counts.get(pair.ref, 0))
                stats = frequency_stats[bucket]
                stats.reference_length += 1
                stats.correct += pair.op == CORRECT
                stats.substitutions += pair.op == SUBSTITUTION
                stats.deletions += pair.op == DELETION
                frequency_tokens[bucket][pair.ref] += 1
        for pair in utterance.characters.pairs:
            if pair.op == SUBSTITUTION:
                char_confusions[(pair.ref, pair.hyp)] += 1
            elif pair.op == DELETION:
                char_deleted[pair.ref] += 1
            elif pair.op == INSERTION:
                char_inserted[pair.hyp] += 1
        for span in error_spans(utterance.words):
            span_types[span["type"]] += 1
            if len(span_examples[span["type"]]) < 15:
                span_examples[span["type"]].append({"record_id": utterance.record_id, **span})

    most_missed = [
        {"word": word, "occurrences": occurrences[word], "errors": count,
         "error_rate": count / occurrences[word],
         "train_count": None if train_counts is None else train_counts.get(word, 0)}
        for word, count in missed.items() if occurrences[word] >= min_occurrences
    ]
    most_missed.sort(key=lambda row: (-row["errors"], -row["error_rate"], row["word"]))

    frequency = []
    for _, _, label in FREQUENCY_BINS:
        stats = frequency_stats.get(label)
        if stats is None or stats.reference_length == 0:
            continue
        frequency.append({
            "bucket": label,
            "reference_tokens": stats.reference_length,
            "distinct_words": len(frequency_tokens[label]),
            # Insertions cannot be attributed to a reference word, so this is
            # the share of reference tokens that were substituted or deleted.
            "token_error_rate": (stats.substitutions + stats.deletions) / stats.reference_length,
            "substitutions": stats.substitutions,
            "deletions": stats.deletions,
        })

    def ranked(counter: Counter, name: str) -> List[dict]:
        return [{name: key, "count": count} for key, count in counter.most_common(top)]

    return {
        "error_span_types": dict(span_types),
        "error_span_examples": dict(span_examples),
        "top_substitutions": [
            {"reference": ref, "hypothesis": hyp, "count": count}
            for (ref, hyp), count in substitutions.most_common(top)
        ],
        "top_deletions": ranked(deletions, "word"),
        "top_insertions": ranked(insertions, "word"),
        "most_misrecognized_words": most_missed[:top],
        "word_frequency_effect": frequency,
        "character_confusions": [
            {"reference": _show(ref), "hypothesis": _show(hyp), "count": count}
            for (ref, hyp), count in char_confusions.most_common(top)
        ],
        "character_deletions": [{"character": _show(c), "count": n} for c, n in char_deleted.most_common(top)],
        "character_insertions": [{"character": _show(c), "count": n} for c, n in char_inserted.most_common(top)],
        "min_occurrences_for_word_ranking": min_occurrences,
    }

def _show(character: str) -> str:
    return "<space>" if character == " " else character

def per_utterance_distribution(utterances: Sequence[ScoredUtterance]) -> dict:
    def describe(values: List[float]) -> dict:
        if not values:
            return {"count": 0}
        ordered = sorted(values)
        return {
            "count": len(ordered),
            "mean": sum(ordered) / len(ordered),
            "median": median(ordered),
            "min": ordered[0],
            "max": ordered[-1],
            "perfect": sum(value == 0 for value in ordered),
            "at_least_100pct": sum(value >= 1.0 for value in ordered),
        }

    wers = [u.word_stats.rate for u in utterances if u.word_stats.rate is not None]
    cers = [u.char_stats.rate for u in utterances if u.char_stats.rate is not None]
    return {"wer": describe(wers), "cer": describe(cers),
            "empty_hypotheses": sum(not u.hypothesis.strip() for u in utterances)}

def classify(
    utterances: Sequence[ScoredUtterance], train_counts: Optional[Counter] = None, top: int = 30,
) -> dict:
    return {
        "per_utterance": per_utterance_distribution(utterances),
        "words": word_level_summary(utterances, train_counts, top),
        "breakdowns": {name: breakdown(utterances, key) for name, key in METADATA_GROUPS.items()},
    }

__all__ = [
    "ScoredUtterance", "NEAR_MISS_RATIO", "DURATION_BINS", "FREQUENCY_BINS", "METADATA_GROUPS",
    "duration_bucket", "frequency_bucket", "error_spans", "breakdown", "word_level_summary",
    "per_utterance_distribution", "classify",
]
