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
