import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import torch
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

from ..models.load_pretrained import load_checkpoint
from ..tokenizer.tokenizer import CTCTokenizer
from ..training.train import select_device


DECODERS = ("greedy",)
DECODING = {"greedy": "greedy CTC (argmax per frame, collapse repeats, drop blank)"}


@dataclass
class LoadedModel:
    model: Wav2Vec2ForCTC
    features: Wav2Vec2FeatureExtractor
    tokenizer: CTCTokenizer
    device: torch.device
    checkpoint: Path
    decoder: str = "greedy"

    def info(self) -> dict:
        return {
            "checkpoint": self.checkpoint.as_posix(),
            "device": str(self.device),
            "decoder": self.decoder,
            "decoding": DECODING[self.decoder],
            "vocab_size": self.tokenizer.vocab_size,
            "blank_id": self.tokenizer.blank_id,
            "normalization_preset": self.tokenizer.normalization_preset,
            "sample_rate": self.features.sampling_rate,
            "feat_extract_norm": self.model.config.feat_extract_norm,
        }


def resolve_checkpoint(path: Path) -> Path:
    """Accept a run directory (containing ``best/``) or the checkpoint directory itself."""
    path = Path(path)
    for candidate in (path / "best", path):
        if (candidate / "config.json").is_file():
            weights = "adapter.safetensors" if (candidate / "base_model.json").is_file() else "model.safetensors"
            missing = [name for name in (weights, "vocab.json", "preprocessor_config.json")
                       if not (candidate / name).is_file()]
            if missing:
                raise FileNotFoundError(f"{candidate}: incomplete checkpoint, missing {', '.join(missing)}")
            return candidate
    raise FileNotFoundError(f"{path}: no checkpoint found (expected config.json here or in {path / 'best'})")


def load_model(checkpoint: Path, device: str = "auto", decoder: str = "greedy") -> LoadedModel:
    if decoder not in DECODERS:
        raise ValueError(f"Unsupported decoder {decoder!r}; available: {', '.join(DECODERS)}")
    directory = resolve_checkpoint(checkpoint)
    selected = select_device(device)
    model, features, tokenizer = load_checkpoint(directory)
    model.to(selected)
    model.eval()
    return LoadedModel(model, features, tokenizer, selected, directory, decoder)


def add_model_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--checkpoint", type=Path, required=True,
                        help="run directory (with best/) or checkpoint directory")
    parser.add_argument("--device", choices=("auto", "cpu", "mps", "cuda"), default="auto")
    parser.add_argument("--decoder", choices=DECODERS, default="greedy")


def main() -> None:
    parser = argparse.ArgumentParser(description="Load a fine-tuned checkpoint and print its inference settings")
    add_model_arguments(parser)
    options = parser.parse_args()
    try:
        loaded = load_model(options.checkpoint, options.device, options.decoder)
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(loaded.info(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
