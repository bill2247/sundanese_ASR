from dataclasses import dataclass


def edit_count(reference, prediction) -> int:
    previous = list(range(len(prediction) + 1))
    for index, expected in enumerate(reference, start=1):
        current = [index]
        for offset, actual in enumerate(prediction, start=1):
            current.append(min(previous[offset] + 1, current[-1] + 1, previous[offset - 1] + (expected != actual)))
        previous = current
    return previous[-1]


@dataclass
class ErrorRates:
    words: int = 0
    characters: int = 0
    word_errors: int = 0
    char_errors: int = 0

    def add(self, reference: str, prediction: str) -> None:
        expected = reference.split()
        actual = prediction.split()
        self.words += len(expected)
        self.characters += len(reference)
        self.word_errors += edit_count(expected, actual)
        self.char_errors += edit_count(reference, prediction)

    def rates(self) -> dict[str, float]:
        return {"wer": self.word_errors / self.words, "cer": self.char_errors / self.characters}


def metric_key(row) -> tuple[float, float, float]:
    return row["wer"], row["cer"], row["loss"]


def has_learned_words(row: dict) -> bool:
    return (not row.get("head_only", False) and row["wer"] < 0.98 and row["cer"] <= 0.65
            and row["predicted_word_ratio"] >= 0.45 and row["empty_prediction_rate"] <= 0.10)


def validation_plateau(
    history: list[dict], head_epochs: int, minimum: int, patience: int, *, gate_best: bool = False,
) -> bool:
    if not patience or len(history) < head_epochs + minimum + patience:
        return False
    adapted = history[head_epochs:]
    if gate_best:
        adapted = [row for row in adapted if has_learned_words(row)]
        if not adapted:
            return False
    best = min(adapted, key=metric_key)
    latest = history[-1]
    if gate_best and not has_learned_words(latest):
        previous = history[:-patience]
        if min(row["cer"] for row in previous) - min(row["cer"] for row in history[-patience:]) >= 0.005:
            return False
    return latest["epoch"] - best["epoch"] >= patience


def refinement_stop_reason(history: list[dict], head_epochs: int, minimum: int, patience: int) -> str | None:
    if not patience or len(history) < head_epochs + minimum + patience:
        return None
    adapted = history[head_epochs:]
    previous, recent = adapted[:-patience], adapted[-patience:]
    wer_delta, cer_delta = 0.003, 0.005
    wer_gain = min(row["wer"] for row in previous) - min(row["wer"] for row in recent)
    cer_gain = min(row["cer"] for row in previous) - min(row["cer"] for row in recent)
    if wer_gain >= wer_delta or cer_gain >= cer_delta:
        return None

    window = [previous[-1], *recent]
    pairs = list(zip(window, window[1:]))
    training_improves = all(right["train_loss"] < left["train_loss"] for left, right in pairs)
    validation_worsens = any(
        window[-1][metric] - window[0][metric] >= delta
        and all(right[metric] >= left[metric] for left, right in pairs)
        for metric, delta in (("wer", wer_delta), ("cer", cer_delta))
    )
    degenerate = all(
        row["empty_prediction_rate"] >= 0.50
        or row["predicted_word_ratio"] < 0.35
        or (row["wer"] >= 0.98 and row["cer"] > 0.65)
        for row in recent
    )
    earlier_loss = min(row["loss"] for row in previous)
    loss_gain = earlier_loss - min(row["loss"] for row in recent)
    if degenerate and loss_gain < 0.01 * earlier_loss:
        return "learning_failure"
    if training_improves and validation_worsens:
        return "overfitting"
    if not degenerate and any(has_learned_words(row) for row in adapted):
        return "convergence"
    return None
