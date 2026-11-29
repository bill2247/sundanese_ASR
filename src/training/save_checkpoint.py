import json
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

import torch
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

from ..tokenizer.tokenizer import CTCTokenizer


def save_json(path: Path, value) -> None:
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        staging = Path(stream.name)
        try:
            json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
            stream.close()
            staging.replace(path)
        finally:
            staging.unlink(missing_ok=True)


def save_model(
    directory: Path, model: Wav2Vec2ForCTC, features: Wav2Vec2FeatureExtractor, tokenizer: CTCTokenizer
) -> None:
    with TemporaryDirectory(dir=directory) as staging:
        model.save_pretrained(staging, safe_serialization=True)
        features.save_pretrained(staging)
        tokenizer.save(staging)
        for item in Path(staging).iterdir():
            item.replace(directory / item.name)


def save_state(path: Path, model: Wav2Vec2ForCTC, optimizer: torch.optim.Optimizer, history: list,
               weights: dict | None = None) -> None:
    with TemporaryDirectory(dir=path.parent) as staging:
        state = Path(staging) / path.name
        weights = model.state_dict() if weights is None else weights
        torch.save({"model": weights, "optimizer": optimizer.state_dict(), "history": history}, state)
        state.replace(path)
