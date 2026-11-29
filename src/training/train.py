import argparse
from hashlib import file_digest
from importlib.metadata import version
import json
import math
from pathlib import Path

import torch
from torch.utils.data import DataLoader

from ..models.load_pretrained import load_checkpoint, load_pretrained
from ..models.mms_adapter import (ADAPTER_MODEL, adapter_optimizer, load_adapter_model, load_trainable_state,
                                  save_adapter_checkpoint, trainable_state)
from ..models.model_config import BASE_MODEL, MODEL_REVISIONS
from ..models.wav2vec_ctc import freeze_features
from ..preprocessing.audio_loader import AudioLoadError
from ..tokenizer.tokenizer import CTCTokenizer
from .batches import AudioSet, Collate, read_manifest
from .callbacks import metric_key
from .save_checkpoint import save_json, save_model, save_state
from .trainer import train_epoch, validate


def positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


def nonnegative(value: str) -> int:
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError("expected a non-negative integer")
    return number


OPTIMIZERS = {"adamw": "AdamW", "adamw8bit": "AdamW8bit"}


def optimizer_class(name: str):
    if name == "adamw8bit":
        try:
            from bitsandbytes.optim import AdamW8bit
        except ImportError as error:
            raise ValueError("--optimizer adamw8bit needs bitsandbytes: pip install bitsandbytes") from error
        return AdamW8bit
    return torch.optim.AdamW


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fine-tune wav2vec 2.0 with the Sundanese CTC tokenizer")
    parser.add_argument("--manifest", type=Path, default=Path("data/preprocessed/preprocessed_manifest.csv"))
    parser.add_argument("--tokenizer", type=Path, default=Path("data/tokenizer"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model", default=BASE_MODEL)
    parser.add_argument("--revision")
    parser.add_argument("--epochs", type=positive, default=5)
    parser.add_argument("--batch-size", type=positive, default=2)
    parser.add_argument("--accumulation", type=positive, default=4)
    parser.add_argument("--learning-rate", type=float, default=3e-5)
    parser.add_argument("--head-epochs", type=nonnegative, default=0,
                        help="number of initial epochs that train only the CTC head")
    parser.add_argument("--head-learning-rate", type=float, default=1e-3)
    parser.add_argument("--pad-samples", type=positive, help="pad audio to a multiple of this sample count")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--encoder", choices=("frozen", "unfrozen"), default="frozen")
    parser.add_argument("--adapter", metavar="LANG",
                        help=f"train only the MMS language adapter and CTC head of LANG (e.g. sun); "
                             f"--model defaults to {ADAPTER_MODEL}")
    parser.add_argument("--optimizer", choices=OPTIMIZERS, default="adamw",
                        help="adamw8bit (bitsandbytes, CUDA only) cuts optimizer memory about 4x, "
                             "needed to fully fine-tune facebook/mms-1b on a 16 GB GPU")
    parser.add_argument("--device", choices=("auto", "cpu", "mps", "cuda"), default="auto")
    parser.add_argument("--train-limit", type=positive)
    parser.add_argument("--validation-limit", type=positive)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--no-state", action="store_true")
    parser.add_argument("--test", action="store_true")
    return parser


def select_device(name: str) -> torch.device:
    available = {"cuda": torch.cuda.is_available(), "mps": torch.backends.mps.is_available(), "cpu": True}
    if name == "auto":
        name = next(key for key, usable in available.items() if usable)
    if not available[name]:
        raise ValueError(f"Requested device is unavailable: {name}")
    return torch.device(name)


def make_loader(data, options, collate, seed=None):
    generator = torch.Generator().manual_seed(seed) if seed is not None else None
    return DataLoader(data, batch_size=options.batch_size, collate_fn=collate, shuffle=seed is not None,
                      generator=generator)


def run_settings(options, device, tokenizer, revision, counts):
    fields = ("model", "batch_size", "accumulation", "learning_rate", "seed", "encoder",
              "train_limit", "validation_limit", "no_state", "adapter")
    with options.manifest.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    return {
        **{field: getattr(options, field) for field in fields},
        **({"head_epochs": options.head_epochs, "head_learning_rate": options.head_learning_rate}
           if options.head_epochs else {}),
        **({"pad_samples": options.pad_samples} if options.pad_samples else {}),
        "revision": revision,
        "device": str(device),
        "manifest_sha256": digest,
        "records": counts,
        "tokenizer": {"vocab": tokenizer.vocab, "blank": tokenizer.blank_id,
                      "normalization": tokenizer.normalization_preset},
        "optimizer": OPTIMIZERS[getattr(options, "optimizer", "adamw")],
        "gradient_checkpointing": True,
        "gradient_clip": 1.0,
        "versions": {library: version(library) for library in ("torch", "transformers", "numpy", "scipy")},
    }


def make_optimizer(model, options, head_only):
    if options.adapter:
        return adapter_optimizer(model, options.learning_rate)
    if head_only:
        model.freeze_base_model()
        rate = options.head_learning_rate
    else:
        if options.head_epochs:
            model.wav2vec2.requires_grad_(True)
        freeze_features(model, options.encoder == "frozen")
        rate = options.learning_rate
    return optimizer_class(options.optimizer)((p for p in model.parameters() if p.requires_grad), lr=rate)


MACHINE_SETTINGS = ("device", "versions", "pad_samples")

def same_run(saved: dict, current: dict) -> bool:
    strip = lambda settings: {key: value for key, value in settings.items()
                              if key not in MACHINE_SETTINGS and not (key == "adapter" and value is None)}
    return strip(saved) == strip(current)


def run_train(options) -> list[dict]:
    if not math.isfinite(options.learning_rate) or options.learning_rate <= 0:
        raise ValueError("Learning rate must be finite and positive")
    if options.head_epochs > options.epochs:
        raise ValueError("--head-epochs cannot exceed --epochs")
    if options.head_epochs and (not math.isfinite(options.head_learning_rate) or options.head_learning_rate <= 0):
        raise ValueError("Head learning rate must be finite and positive")
    if options.adapter and (options.head_epochs or options.encoder != "frozen"):
        raise ValueError("--adapter trains only the adapter and CTC head; drop --head-epochs and --encoder")
    if options.resume and options.no_state:
        raise ValueError("--resume requires saved training state")
    directory = options.output
    state = directory / "last.pt"
    if options.resume and not state.is_file():
        raise FileNotFoundError(state)
    if not options.resume and directory.exists() and any(directory.iterdir()):
        raise ValueError(f"{directory}: choose an empty output directory or use --resume")

    device = select_device(options.device)
    splits = read_manifest(options.manifest)
    train = AudioSet(splits["train"], options.train_limit, options.seed)
    validation = AudioSet(splits["validation"], options.validation_limit, options.seed)
    tokenizer = CTCTokenizer.load(options.tokenizer)
    torch.manual_seed(options.seed)
    if options.adapter:
        if options.model == BASE_MODEL:
            options.model = ADAPTER_MODEL
        revision = options.revision or MODEL_REVISIONS.get(options.model)
        texts = [record.text for split in ("train", "validation") for record in splits[split]]
        model, features, tokenizer = load_adapter_model(options.model, revision, options.adapter, tokenizer, texts)
    else:
        revision = options.revision or MODEL_REVISIONS.get(options.model)
        model, features = load_pretrained(options.model, revision, tokenizer)
    settings = run_settings(options, device, tokenizer, revision, {"train": len(train), "validation": len(validation)})
    directory.mkdir(parents=True, exist_ok=True)
    settings_file = directory / "run.json"
    if options.resume and not same_run(json.loads(settings_file.read_text()), settings):
        raise ValueError(f"{settings_file}: configuration changed since the saved run")

    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.to(device)
    collate = Collate(features, tokenizer, options.pad_samples)
    valid_batches = make_loader(validation, options, collate)
    best = directory / "best"
    best.mkdir(exist_ok=True)
    history = []
    previous = None
    if options.resume:
        previous = torch.load(state, map_location="cpu", weights_only=True)
        if options.adapter:
            load_trainable_state(model, previous["model"])
        else:
            model.load_state_dict(previous["model"])
        history = previous["history"]
    else:
        save_json(settings_file, settings)
    head_only = len(history) < options.head_epochs
    optimizer = make_optimizer(model, options, head_only)
    # The encoder starts with a fresh optimizer on the first fine-tuning epoch.
    if previous is not None and head_only == (len(history) <= options.head_epochs):
        optimizer.load_state_dict(previous["optimizer"])
    del previous

    best_key = min((metric_key(row) for row in history), default=(math.inf, math.inf, math.inf))
    for epoch in range(len(history) + 1, options.epochs + 1):
        if head_only and epoch > options.head_epochs:
            head_only = False
            optimizer = make_optimizer(model, options, head_only)
        trainable = sum(parameter.numel() for parameter in model.wav2vec2.feature_extractor.parameters()
                        if parameter.requires_grad)
        torch.manual_seed(options.seed + epoch)
        batches = make_loader(train, options, collate, options.seed + epoch)
        train_loss = train_epoch(model, batches, optimizer, device, options.accumulation, head_only=head_only)
        metrics = validate(model, valid_batches, device, tokenizer)
        row = {"epoch": epoch, "train_loss": train_loss, **metrics, "feature_parameters": trainable}
        if options.head_epochs:
            row["head_only"] = head_only
        if not all(math.isfinite(value) for value in row.values()):
            raise ValueError(f"Non-finite metrics at epoch {epoch}: {row}")
        history.append(row)
        if metric_key(row) < best_key:
            best_key = metric_key(row)
            if options.adapter:
                save_adapter_checkpoint(best, model, features, tokenizer, options.model, revision)
            else:
                save_model(best, model, features, tokenizer)
        if not options.no_state:
            save_state(state, model, optimizer, history, trainable_state(model) if options.adapter else None)
        save_json(directory / "history.json", history)
        print(json.dumps(row), flush=True)
    return history


def run_test(options) -> None:
    device = select_device(options.device)
    records = read_manifest(options.manifest)["test"]
    model, features, tokenizer = load_checkpoint(options.output / "best")
    model.to(device)
    batches = make_loader(AudioSet(records, None, options.seed), options, Collate(features, tokenizer, options.pad_samples))
    examples = []
    metrics = validate(model, batches, device, tokenizer, examples)
    save_json(options.output / "test.json", {**metrics, "records": len(records), "predictions": examples})
    print(json.dumps(metrics), flush=True)


def main() -> None:
    parser = make_parser()
    options = parser.parse_args()
    try:
        if options.test:
            run_test(options)
        else:
            run_train(options)
    except (AudioLoadError, ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
