"""Build checkpoints with the architectures of the team's MMS models, for timing only.

Inference speed depends on the architecture, not on the weight values (checked in E6), so E6 can be measured
before the fine-tuned checkpoints are shared:

- ``mms-300m``: facebook/mms-300m encoder with a new, untrained CTC head over the project vocabulary.
  Same architecture as the MMS-300M fine-tuned model; its transcriptions are meaningless.
- ``mms-1b-all-sun``: facebook/mms-1b-all with Meta's Sundanese adapter (zero-shot), saved in the compact adapter
  format of src.models.mms_adapter. Same architecture as the adapter fine-tuned model, and a working model.
"""

import argparse
from pathlib import Path

from src.models.load_pretrained import load_pretrained
from src.models.mms_adapter import ADAPTER_MODEL, load_adapter_model, save_adapter_checkpoint
from src.models.model_config import MODEL_REVISIONS
from src.tokenizer.tokenizer import CTCTokenizer
from src.training.batches import read_manifest
from src.training.save_checkpoint import save_model


CHOICES = ("mms-300m", "mms-1b-all-sun")


def prepare(name: str, output: Path, manifest: Path, tokenizer_dir: Path) -> Path:
    directory = output / name / "best"
    if directory.exists() and any(directory.iterdir()):
        raise ValueError(f"{directory}: already exists")
    directory.mkdir(parents=True, exist_ok=True)
    tokenizer = CTCTokenizer.load(tokenizer_dir)
    if name == "mms-300m":
        source = "facebook/mms-300m"
        model, features = load_pretrained(source, MODEL_REVISIONS[source], tokenizer)
        save_model(directory, model, features, tokenizer)
    else:
        splits = read_manifest(manifest)
        texts = [record.text for split in ("train", "validation") for record in splits[split]]  # as src.training
        revision = MODEL_REVISIONS[ADAPTER_MODEL]
        model, features, tokenizer = load_adapter_model(ADAPTER_MODEL, revision, "sun", tokenizer, texts)
        save_adapter_checkpoint(directory, model, features, tokenizer, ADAPTER_MODEL, revision)
    return directory


def main() -> None:
    parser = argparse.ArgumentParser(description="Build MMS checkpoints for the E6 benchmark")
    parser.add_argument("models", nargs="+", choices=CHOICES)
    parser.add_argument("--output", type=Path, default=Path("experiments/fine_tuning/runs/benchmark"))
    parser.add_argument("--manifest", type=Path, default=Path("data/preprocessed/preprocessed_manifest.csv"))
    parser.add_argument("--tokenizer", type=Path, default=Path("data/tokenizer"))
    options = parser.parse_args()
    try:
        for name in options.models:
            print(f"{name}: {prepare(name, options.output, options.manifest, options.tokenizer)}", flush=True)
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
