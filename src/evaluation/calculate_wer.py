from __future__ import annotations
from dataclasses import dataclass, field
from typing import Iterable, Optional, Tuple
from .align_transcripts import Alignment, align_words

# WER = (S + D + I) / reference words. The corpus rate is total errors / total reference words
@dataclass
class ErrorStats:
    reference_length: int = 0
    substitutions: int = 0
    deletions: int = 0
    insertions: int = 0
    correct: int = 0
    utterances: int = 0

    @property
    def errors(self) -> int:
        return self.substitutions + self.deletions + self.insertions

    @property
    def rate(self) -> Optional[float]:
        if self.reference_length == 0:
            return 0.0 if self.errors == 0 else None
        return self.errors / self.reference_length

    def add(self, alignment: Alignment) -> "ErrorStats":
        counts = alignment.counts
        self.reference_length += alignment.reference_length
        self.substitutions += counts["S"]
        self.deletions += counts["D"]
        self.insertions += counts["I"]
        self.correct += counts["C"]
        self.utterances += 1
        return self

    def merge(self, other: "ErrorStats") -> "ErrorStats":
        for name in ("reference_length", "substitutions", "deletions", "insertions", "correct", "utterances"):
            setattr(self, name, getattr(self, name) + getattr(other, name))
        return self

    def to_dict(self) -> dict:
        return {
            "rate": self.rate,
            "errors": self.errors,
            "reference_length": self.reference_length,
            "substitutions": self.substitutions,
            "deletions": self.deletions,
            "insertions": self.insertions,
            "correct": self.correct,
            "utterances": self.utterances,
        }

def word_stats(reference: str, hypothesis: str) -> ErrorStats:
    return ErrorStats().add(align_words(reference, hypothesis))

def wer(reference: str, hypothesis: str) -> Optional[float]:
    return word_stats(reference, hypothesis).rate

def corpus_word_stats(pairs: Iterable[Tuple[str, str]]) -> ErrorStats:
    total = ErrorStats()
    for reference, hypothesis in pairs:
        total.add(align_words(reference, hypothesis))
    return total

def corpus_wer(pairs: Iterable[Tuple[str, str]]) -> Optional[float]:
    """Aggregate WER over (reference, hypothesis) pairs."""
    return corpus_word_stats(pairs).rate

__all__ = ["ErrorStats", "word_stats", "wer", "corpus_word_stats", "corpus_wer"]
