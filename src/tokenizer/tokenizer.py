from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np

from .build_vocabulary import PAD_TOKEN, UNK_TOKEN, WORD_DELIMITER
from .normalize_transcript import get_preset, normalize_transcript


VOCAB_FILE = "vocab.json"
CONFIG_FILE = "tokenizer_config.json"
UNKNOWN_POLICIES = ("unk", "error")


class CTCTokenizer:
    def __init__(
        self,
        vocab: dict[str, int],
        pad_token: str = PAD_TOKEN,
        unk_token: str = UNK_TOKEN,
        word_delimiter_token: str = WORD_DELIMITER,
        normalization_preset: str = "default",
    ):
        ids = sorted(vocab.values())
        if ids != list(range(len(vocab))):
            raise ValueError("vocabulary IDs must be unique and contiguous from 0")
        for token in (pad_token, unk_token, word_delimiter_token):
            if token not in vocab:
                raise ValueError(f"special token {token!r} missing from vocabulary")
        get_preset(normalization_preset)
        self.vocab = dict(vocab)
        self.id_to_token = {index: token for token, index in vocab.items()}
        self.pad_token, self.unk_token, self.word_delimiter_token = pad_token, unk_token, word_delimiter_token
        self.pad_id = vocab[pad_token]
        self.unk_id = vocab[unk_token]
        self.word_delimiter_id = vocab[word_delimiter_token]
        self.normalization_preset = normalization_preset


    @property
    def blank_id(self) -> int:
        return self.pad_id

    @property
    def vocab_size(self) -> int:
        return len(self.vocab)

    def __len__(self) -> int:
        return len(self.vocab)

    # encoding
    def normalize(self, text: str) -> str:
        return normalize_transcript(text, self.normalization_preset)

    def unknown_characters(self, text: str) -> list[str]:
        return sorted({char for char in text if char != " " and char not in self.vocab})

    def encode(self, text: str, normalize: bool = False, unknown: str = "unk") -> list[int]:
        if unknown not in UNKNOWN_POLICIES:
            raise ValueError(f"unknown={unknown!r}, expected one of {UNKNOWN_POLICIES}")
        if normalize:
            text = self.normalize(text)
        if unknown == "error":
            missing = self.unknown_characters(text)
            if missing:
                raise ValueError(f"characters not in vocabulary: {missing} in {text!r}")
        labels: list[int] = []
        for position, word in enumerate(text.split()):
            if position:
                labels.append(self.word_delimiter_id)
            labels.extend(self.vocab.get(char, self.unk_id) for char in word)
        return labels

    def encode_batch(self, texts: Iterable[str], normalize: bool = False, unknown: str = "unk") -> list[list[int]]:
        return [self.encode(text, normalize, unknown) for text in texts]

    # decoding
    def decode(self, ids: Sequence[int] | np.ndarray, ctc: bool = False) -> str:
        ids = [int(i) for i in np.asarray(ids).reshape(-1)]
        if ctc:
            ids = [token for index, token in enumerate(ids) if index == 0 or token != ids[index - 1]]
        pieces = []
        for token_id in ids:
            if token_id == self.pad_id or token_id < 0:  # pad/blank, or -100 label padding
                continue
            if token_id == self.word_delimiter_id:
                pieces.append(" ")
            else:
                pieces.append(self.id_to_token.get(token_id, self.unk_token))
        return " ".join("".join(pieces).split())

    def ctc_decode(self, frame_ids: Sequence[int] | np.ndarray) -> str:
        return self.decode(frame_ids, ctc=True)

    def greedy_decode(self, logits: Any) -> list[str]:
        """Decode logits shaped ``(frames, vocab)`` or ``(batch, frames, vocab)``."""
        array = np.asarray(logits)
        if array.ndim == 2:
            array = array[None]
        if array.ndim != 3 or array.shape[-1] != self.vocab_size:
            raise ValueError(f"expected (batch, frames, {self.vocab_size}) logits, got {array.shape}")
        return [self.ctc_decode(row) for row in array.argmax(axis=-1)]

    def save(self, directory: str | Path, extra: dict[str, Any] | None = None) -> Path:
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        with (directory / VOCAB_FILE).open("w", encoding="utf-8") as stream:
            json.dump(self.vocab, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
        config = {
            # Keys read by transformers.Wav2Vec2CTCTokenizer.from_pretrained.
            "tokenizer_class": "Wav2Vec2CTCTokenizer",
            "pad_token": self.pad_token,
            "unk_token": self.unk_token,
            "word_delimiter_token": self.word_delimiter_token,
            "bos_token": None,
            "eos_token": None,
            "do_lower_case": False,
            # Project metadata: how text must be normalized before encoding.
            "sundanese_asr": {
                "blank_token": self.pad_token,
                "blank_id": self.blank_id,
                "vocab_size": self.vocab_size,
                "normalization_preset": self.normalization_preset,
                "normalization": get_preset(self.normalization_preset).to_dict(),
                **(extra or {}),
            },
        }
        with (directory / CONFIG_FILE).open("w", encoding="utf-8") as stream:
            json.dump(config, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
        return directory

    @classmethod
    def load(cls, directory: str | Path = "data/tokenizer") -> "CTCTokenizer":
        directory = Path(directory)
        with (directory / VOCAB_FILE).open(encoding="utf-8") as stream:
            vocab = json.load(stream)
        config: dict[str, Any] = {}
        if (directory / CONFIG_FILE).exists():
            with (directory / CONFIG_FILE).open(encoding="utf-8") as stream:
                config = json.load(stream)
        project = config.get("sundanese_asr", {})
        return cls(
            vocab,
            pad_token=config.get("pad_token", PAD_TOKEN),
            unk_token=config.get("unk_token", UNK_TOKEN),
            word_delimiter_token=config.get("word_delimiter_token", WORD_DELIMITER),
            normalization_preset=project.get("normalization_preset", "default"),
        )
