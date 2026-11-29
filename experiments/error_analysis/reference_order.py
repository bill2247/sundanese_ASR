"""Inspect filename-adjacent reference similarity without changing labels or splits."""

from collections import defaultdict
import re

from src.evaluation.align_transcripts import align_words


def assess_order(references, predictions, *, radius=3, minimum_records=5):
    if references.keys() != predictions.keys():
        raise ValueError("Reference and prediction IDs differ")
    tracks = defaultdict(dict)
    for record_id, reference in references.items():
        match = re.fullmatch(r"(.+_T\d+)_(\d+)\.wav", record_id, flags=re.IGNORECASE)
        if match is not None:
            tracks[match[1]][int(match[2])] = (reference, predictions[record_id])

    offsets = range(-radius, radius + 1)
    report = []
    for track, clips in sorted(tracks.items()):
        common = [index for index in sorted(clips) if all(index + offset in clips for offset in offsets)]
        if len(common) < minimum_records:
            continue
        comparisons = []
        for offset in offsets:
            alignments = [align_words(clips[index + offset][0], clips[index][1]) for index in common]
            reference_words = sum(row.reference_length for row in alignments)
            if reference_words == 0:
                break
            comparisons.append({
                "offset": offset,
                "wer": sum(row.errors for row in alignments) / reference_words,
                "reference_words": reference_words,
            })
        if len(comparisons) == len(offsets):
            best = min(comparisons, key=lambda item: (item["wer"], abs(item["offset"])))
            report.append({
                "track": track, "utterances": len(common), "offsets": comparisons,
                "best_offset": best["offset"], "lowest_wer": best["wer"],
            })
    return report
