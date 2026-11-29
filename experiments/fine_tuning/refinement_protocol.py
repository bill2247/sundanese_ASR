"""Prepare reproducible training subsets and compare validation evidence for MMS refinement."""

from collections import defaultdict
from dataclasses import asdict, dataclass
from random import Random

from src.training.callbacks import has_learned_words, metric_key


@dataclass(frozen=True)
class Candidate:
    name: str
    top_layers: int
    learning_rate: float
    encoder: str = "frozen"
    speed_probability: float = 0.0
    fine_tuning_head_rate: float = 3e-4
    head_epochs: int = 2
    accumulation: int = 4
    schedule: str = "warmup_constant"
    warmup_ratio: float = 0.05
    weight_decay: float = 0.01
    factor: str = "Backbone"

    def arguments(self):
        return ["--top-layers", self.top_layers, "--learning-rate", self.learning_rate,
                "--encoder", self.encoder, "--speed-probability", self.speed_probability,
                "--fine-tuning-head-rate", self.fine_tuning_head_rate, "--head-epochs", self.head_epochs,
                "--accumulation", self.accumulation, "--schedule", self.schedule,
                "--warmup-ratio", self.warmup_ratio, "--weight-decay", self.weight_decay]


CANDIDATES = (
    Candidate("depth-08-rate-3e-5", 8, 3e-5),
    Candidate("depth-16-rate-3e-5", 16, 3e-5),
    Candidate("depth-16-rate-1e-4", 16, 1e-4),
    Candidate("depth-16-rate-1e-5", 16, 1e-5),
    Candidate("head-short", 24, 3e-5, fine_tuning_head_rate=1e-4, head_epochs=1, factor="Kepala CTC"),
    Candidate("batch-eight", 16, 3e-5, fine_tuning_head_rate=1e-3, head_epochs=3,
              accumulation=8, factor="Batch efektif"),
    Candidate("linear", 16, 3e-5, accumulation=2, schedule="linear", warmup_ratio=0.0,
              speed_probability=0.25, factor="Jadwal dan warmup"),
    Candidate("cosine", 16, 3e-5, schedule="cosine", warmup_ratio=0.10, weight_decay=0.0,
              factor="Regularisasi"),
    Candidate("speed", 16, 3e-5, speed_probability=0.50, weight_decay=0.05, factor="Augmentasi"),
)

ENCODER_CONTROL = Candidate("depth-16-rate-3e-5-unfrozen", 16, 3e-5, "unfrozen", factor="Ekstraktor konvolusional")


def duration_group(row):
    duration = float(row["duration_seconds"])
    return sum(duration >= boundary for boundary in (3, 6, 10))


def representative_sample(rows, count, seed):
    """Cycle proportional quotas over corpus, speaker, and duration strata."""
    if not 0 < count <= len(rows):
        raise ValueError(f"Expected {count} training utterances, found {len(rows)} available")
    groups = defaultdict(list)
    for row in rows:
        groups[row["source_id"], row["speaker_id"], duration_group(row)].append(row)
    order = sorted(groups, key=lambda key: (-(len(groups[key]) * count % len(rows)), key))
    quotas = {key: len(group) * count // len(rows) for key, group in groups.items()}
    for key in order[:count - sum(quotas.values())]:
        quotas[key] += 1
    random = Random(seed)
    selected = [row for key in sorted(groups)
                for row in random.sample(sorted(groups[key], key=lambda row: row["record_id"]), quotas[key])]
    return sorted(selected, key=lambda row: row["record_id"])


def choose_sanity_rows(rows, qc_by_id, count, seed):
    clean = [row for row in rows if 1.5 <= float(row["duration_seconds"]) <= 5.0
             and qc_by_id[row["record_id"]]["quality"].strip().lower() == "good"
             and not qc_by_id[row["record_id"]]["issues"].strip()]
    sources = sorted({row["source_id"] for row in rows})
    per_source, remainder = divmod(count, len(sources))
    return [row for index, source in enumerate(sources)
            for row in representative_sample([item for item in clean if item["source_id"] == source],
                                             per_source + (index < remainder), seed)]


def sanity_evidence(initial, history):
    selected = min((row for row in history if not row.get("head_only")), key=metric_key)
    return {
        "initial": initial,
        "best": selected,
        "passed": (
            initial["wer"] - selected["wer"] >= 0.15
            and initial["cer"] - selected["cer"] >= 0.20
            and selected["cer"] <= 0.50
            and selected["weight_delta"]["head"] > 0
            and selected["weight_delta"]["backbone"] > 0
            and any(row["max_head_grad_norm"] > 0 for row in history)
            and any(row["max_backbone_grad_norm"] > 0 for row in history)
            and sum(row["optimizer_attempts"] - row["overflow_steps"] for row in history) > 0
        ),
    }


def trial_result(candidate, history, seconds):
    eligible = [row for row in history if has_learned_words(row)]
    fallback = [row for row in history if not row.get("head_only")]
    return {
        "parameters": asdict(candidate), "history": history, "seconds": seconds,
        "best": min(eligible or fallback, key=metric_key if eligible else lambda row: (row["cer"], row["loss"], row["wer"])),
        "eligible": bool(eligible),
    }


def select_candidate(trials):
    return min((trial for trial in trials if trial["eligible"]),
               key=lambda trial: metric_key(trial["best"]), default=None)


def promotion_key(trial):
    row = trial["best"]
    if trial["eligible"]:
        return (0, *metric_key(row))
    return (1, row["cer"], row["loss"], row["wer"])
