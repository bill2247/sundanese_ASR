from __future__ import annotations
from typing import Iterable, Optional, Tuple
from .align_transcripts import align_characters
from .calculate_wer import ErrorStats

# CER = (S + D + I) / reference characters. Whitespace is collapsed and spaces count as characters,

def character_stats(reference: str, hypothesis: str) -> ErrorStats:
    return ErrorStats().add(align_characters(reference, hypothesis))

def cer(reference: str, hypothesis: str) -> Optional[float]:
    return character_stats(reference, hypothesis).rate

def corpus_character_stats(pairs: Iterable[Tuple[str, str]]) -> ErrorStats:
    total = ErrorStats()
    for reference, hypothesis in pairs:
        total.add(align_characters(reference, hypothesis))
    return total

def corpus_cer(pairs: Iterable[Tuple[str, str]]) -> Optional[float]:
    return corpus_character_stats(pairs).rate

__all__ = ["character_stats", "cer", "corpus_character_stats", "corpus_cer"]
