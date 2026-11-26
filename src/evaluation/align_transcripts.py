from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from typing import Callable, List, Optional, Sequence

CORRECT, SUBSTITUTION, DELETION, INSERTION = "C", "S", "D", "I"

@dataclass(frozen=True)
class AlignedPair:
    op: str
    ref: Optional[str]
    hyp: Optional[str]

@dataclass(frozen=True)
class Alignment:
    pairs: List[AlignedPair]

    @property
    def counts(self) -> dict:
        counts = Counter(pair.op for pair in self.pairs)
        return {op: counts.get(op, 0) for op in (CORRECT, SUBSTITUTION, DELETION, INSERTION)}

    @property
    def errors(self) -> int:
        counts = self.counts
        return counts[SUBSTITUTION] + counts[DELETION] + counts[INSERTION]

    @property
    def reference_length(self) -> int:
        return sum(pair.ref is not None for pair in self.pairs)

    @property
    def hypothesis_length(self) -> int:
        return sum(pair.hyp is not None for pair in self.pairs)

    def to_rows(self) -> List[list]:
        return [[pair.op, pair.ref, pair.hyp] for pair in self.pairs]

    def render(self, joiner: str = " ") -> str:
        refs, hyps, ops = [], [], []
        for pair in self.pairs:
            ref = pair.ref if pair.ref is not None else "*"
            hyp = pair.hyp if pair.hyp is not None else "*"
            width = max(len(ref), len(hyp), 1)
            refs.append(ref.ljust(width))
            hyps.append(hyp.ljust(width))
            ops.append(("" if pair.op == CORRECT else pair.op).ljust(width))
        return "\n".join((
            "REF: " + joiner.join(refs),
            "HYP: " + joiner.join(hyps),
            "     " + joiner.join(ops),
        )).rstrip()

def _levenshtein(a: str, b: str) -> int:
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, start=1):
        current = [i]
        for j, y in enumerate(b, start=1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (x != y)))
        previous = current
    return previous[-1]

@lru_cache(maxsize=200_000)
def word_distance(a: str, b: str) -> float:
    return _levenshtein(a, b) / max(len(a), len(b), 1)

def align(
    reference: Sequence[str], hypothesis: Sequence[str],
    distance: Optional[Callable[[str, str], float]] = None,
) -> Alignment:
    rows, cols = len(reference) + 1, len(hypothesis) + 1
    cost = [[(0, 0.0)] * cols for _ in range(rows)]
    for i in range(1, rows):
        cost[i][0] = (i, float(i))
    for j in range(1, cols):
        cost[0][j] = (j, float(j))

    def diagonal(i: int, j: int) -> tuple:
        edits, secondary = cost[i - 1][j - 1]
        a, b = reference[i - 1], hypothesis[j - 1]
        if a == b:
            return edits, secondary
        return edits + 1, secondary + (distance(a, b) if distance else 1.0)

    for i in range(1, rows):
        for j in range(1, cols):
            up, left = cost[i - 1][j], cost[i][j - 1]
            cost[i][j] = min(diagonal(i, j), (up[0] + 1, up[1] + 1.0), (left[0] + 1, left[1] + 1.0))

    pairs: List[AlignedPair] = []
    i, j = len(reference), len(hypothesis)
    while i > 0 or j > 0:
        if i > 0 and j > 0 and cost[i][j] == diagonal(i, j):
            match = reference[i - 1] == hypothesis[j - 1]
            pairs.append(AlignedPair(CORRECT if match else SUBSTITUTION, reference[i - 1], hypothesis[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and cost[i][j] == (cost[i - 1][j][0] + 1, cost[i - 1][j][1] + 1.0):
            pairs.append(AlignedPair(DELETION, reference[i - 1], None))
            i -= 1
        else:
            pairs.append(AlignedPair(INSERTION, None, hypothesis[j - 1]))
            j -= 1
    pairs.reverse()
    return Alignment(pairs)

def align_words(reference: str, hypothesis: str) -> Alignment:
    return align(reference.split(), hypothesis.split(), word_distance)

def align_characters(reference: str, hypothesis: str) -> Alignment:
    return align(list(" ".join(reference.split())), list(" ".join(hypothesis.split())))

__all__ = [
    "CORRECT", "SUBSTITUTION", "DELETION", "INSERTION",
    "AlignedPair", "Alignment", "align", "align_words", "align_characters",
]
