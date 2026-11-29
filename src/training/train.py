import argparse
from hashlib import file_digest
from importlib.metadata import version
import json
import math
from pathlib import Path
from time import perf_counter

import torch
from torch.utils.data import DataLoader
from transformers import get_constant_schedule_with_warmup, get_cosine_schedule_with_warmup, get_linear_schedule_with_warmup

from ..models.load_pretrained import load_checkpoint, load_pretrained
from ..models.model_config import BASE_MODEL, MODEL_REVISIONS
from ..models.wav2vec_ctc import freeze_features
from ..preprocessing.audio_loader import AudioLoadError
from ..tokenizer.tokenizer import CTCTokenizer
from .batches import SPEED_PERCENTAGES, AudioSet, Collate, SpeedPerturbation, read_manifest
from .callbacks import has_learned_words, metric_key, refinement_stop_reason, validation_plateau
from .save_checkpoint import save_json, save_model, save_state
from .trainer import train_epoch, validate


DEFAULT_WEIGHT_DECAY = 0.01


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


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Fine-tune wav2vec 2.0 with the Sundanese CTC tokenizer")
    parser.add_argument("--manifest", type=Path, default=Path("data/preprocessed/preprocessed_manifest.csv"))
    parser.add_argument("--tokenizer", type=Path, default=Path("data/tokenizer"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model", default=BASE_MODEL)
    parser.add_argument("--revision")
    parser.add_argument("--init-checkpoint", type=Path,
                        help="load a trained CTC checkpoint and keep it eligible for selection")
    parser.add_argument("--adapter-only", action="store_true",
                        help="fine-tune the loaded MMS language adapters and CTC head")
    parser.add_argument("--epochs", type=positive, default=5)
    parser.add_argument("--stop-after-epoch", type=positive,
                        help="pause at a completed epoch without changing the scheduling horizon")
    parser.add_argument("--snapshot-epoch", type=positive,
                        help="export the weights at a fixed epoch for a matched comparison")
    parser.add_argument("--last-state-only", action="store_true",
                        help="retain the resumable state and metrics without writing full model checkpoints")
    parser.add_argument("--batch-size", type=positive, default=2)
    parser.add_argument("--accumulation", type=positive, default=4)
    parser.add_argument("--learning-rate", type=float, default=3e-5)
    parser.add_argument("--weight-decay", type=float, default=DEFAULT_WEIGHT_DECAY,
                        help="AdamW weight decay after the CTC-head-only stage")
    parser.add_argument("--schedule", choices=("constant", "linear", "warmup_constant", "cosine"), default="constant",
                        help="learning rate schedule for fine-tuning after the CTC head stage")
    parser.add_argument("--warmup-ratio", type=float, default=0.05,
                        help="fraction of fine-tuning optimizer updates used for linear warmup")
    parser.add_argument("--head-epochs", type=nonnegative, default=0,
                        help="number of initial epochs that train only the CTC head")
    parser.add_argument("--head-learning-rate", type=float, default=1e-3)
    parser.add_argument("--fine-tuning-head-rate", type=float,
                        help="separate learning rate for the CTC head during backbone adaptation")
    parser.add_argument("--frozen-eval", action="store_true")
    parser.add_argument("--monitor-train", type=nonnegative, default=0,
                        help="number of fixed training records to decode after each epoch")
    parser.add_argument("--validate-on-train", action="store_true",
                        help="diagnostic only: score the same training utterances used for fitting")
    parser.add_argument("--patience", type=nonnegative, default=0)
    parser.add_argument("--min-fine-tuning-epochs", type=positive, default=5)
    parser.add_argument("--robust-stop", action="store_true",
                        help="consider validation WER/CER, overfitting, and CTC learning failure")
    parser.add_argument("--gate-best", action="store_true",
                        help="save a best checkpoint only after validation shows word learning")
    parser.add_argument("--pad-samples", type=positive, help="pad audio to a multiple of this sample count")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--encoder", choices=("frozen", "unfrozen"), default="frozen")
    parser.add_argument("--feature-learning-rate-scale", type=float, default=1.0,
                        help="convolutional learning rate multiplier when the extractor is unfrozen")
    parser.add_argument("--top-layers", type=positive,
                        help="only update this many upper Transformer blocks, the CTC head and optional CNN")
    parser.add_argument("--precision", choices=("fp32", "fp16"), default="fp32",
                        help="training forward precision; fp16 requires CUDA")
    parser.add_argument("--speed-probability", type=float, default=0.0,
                        help="probability of changing waveform speed after the CTC-head-only stage")
    parser.add_argument("--device", choices=("auto", "cpu", "mps", "cuda"), default="auto")
    parser.add_argument("--train-limit", type=positive)
    parser.add_argument("--validation-limit", type=positive)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--no-state", action="store_true")
    parser.add_argument("--metrics-only", action="store_true",
                        help="save settings and validation history without model checkpoints")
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
              "train_limit", "validation_limit", "no_state")
    with options.manifest.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    initial_weights = {}
    if options.init_checkpoint is not None:
        with (options.init_checkpoint / "model.safetensors").open("rb") as stream:
            initial_weights["initial_model_sha256"] = file_digest(stream, "sha256").hexdigest()
    return {
        **{field: getattr(options, field) for field in fields},
        **({"head_epochs": options.head_epochs, "head_learning_rate": options.head_learning_rate}
           if options.head_epochs else {}),
        **({"fine_tuning_head_rate": options.fine_tuning_head_rate} if options.fine_tuning_head_rate is not None else {}),
        **({"frozen_eval": True} if options.frozen_eval else {}),
        **({"monitor_train": options.monitor_train} if options.monitor_train else {}),
        **({"validate_on_train": True} if options.validate_on_train else {}),
        **({"gate_best": True} if options.gate_best else {}),
        **({"snapshot_epoch": options.snapshot_epoch} if options.snapshot_epoch else {}),
        **({"robust_stop": True} if options.robust_stop else {}),
        **({"last_state_only": True, "max_epochs": options.epochs} if options.last_state_only else {}),
        **({"adapter_only": True} if options.adapter_only else {}),
        **({"patience": options.patience, "min_fine_tuning_epochs": options.min_fine_tuning_epochs,
            "max_epochs": options.epochs} if options.patience else {}),
        **({"pad_samples": options.pad_samples} if options.pad_samples else {}),
        **({"schedule": options.schedule, "warmup_ratio": options.warmup_ratio,
            "schedule_epochs": options.epochs} if options.schedule != "constant" else {}),
        **({"feature_learning_rate_scale": options.feature_learning_rate_scale}
           if options.feature_learning_rate_scale != 1.0 else {}),
        **({"top_layers": options.top_layers} if options.top_layers is not None else {}),
        **({"weight_decay": options.weight_decay} if options.weight_decay != DEFAULT_WEIGHT_DECAY else {}),
        **({"precision": options.precision} if options.precision != "fp32" else {}),
        **({"speed_probability": options.speed_probability, "speed_percentages": list(SPEED_PERCENTAGES)}
           if options.speed_probability else {}),
        **({"metrics_only": True} if options.metrics_only else {}),
        **initial_weights,
        "revision": revision,
        "device": str(device),
        "manifest_sha256": digest,
        "records": counts,
        "tokenizer": {"vocab": tokenizer.vocab, "blank": tokenizer.blank_id,
                      "normalization": tokenizer.normalization_preset},
        "optimizer": "AdamW",
        "gradient_checkpointing": True,
        "gradient_clip": 1.0,
        "versions": {library: version(library) for library in ("torch", "transformers", "numpy", "scipy")},
    }


def configure_trainable(model, options, head_only):
    if options.adapter_only:
        model.requires_grad_(False)
        for parameter in model._get_adapters().values():
            parameter.requires_grad_(True)
    elif head_only:
        model.freeze_base_model()
    elif options.top_layers is not None:
        layers = model.wav2vec2.encoder.layers
        if options.top_layers > len(layers):
            raise ValueError(f"--top-layers exceeds the model's {len(layers)} Transformer blocks")
        model.freeze_base_model()
        layers[-options.top_layers:].requires_grad_(True)
        if options.encoder == "unfrozen":
            model.wav2vec2.feature_extractor.requires_grad_(True)
    else:
        if options.head_epochs:
            model.wav2vec2.requires_grad_(True)
        freeze_features(model, options.encoder == "frozen")


def make_optimizer(model, options, head_only):
    configure_trainable(model, options, head_only)
    rate = options.head_learning_rate if head_only else options.learning_rate
    trainable = [p for p in model.parameters() if p.requires_grad]
    if not head_only:
        groups = []
        for name, module, group_rate in (
            ("head", model.lm_head, options.fine_tuning_head_rate),
            ("feature_encoder", model.wav2vec2.feature_extractor,
             rate * options.feature_learning_rate_scale if options.feature_learning_rate_scale != 1.0 else None),
        ):
            if group_rate is not None:
                parameters = [p for p in module.parameters() if p.requires_grad]
                ids = {id(p) for p in parameters}
                trainable = [p for p in trainable if id(p) not in ids]
                groups.append({"params": parameters, "lr": group_rate, "name": name})
        if groups:
            trainable = [{"params": trainable, "name": "backbone"}, *groups]
    weight_decay = DEFAULT_WEIGHT_DECAY if head_only else options.weight_decay
    return torch.optim.AdamW(trainable, lr=rate, weight_decay=weight_decay)


def make_schedule(optimizer, options, head_only: bool, records: int):
    if head_only or options.schedule == "constant":
        return None
    updates_per_epoch = math.ceil(records / (options.batch_size * options.accumulation))
    updates = updates_per_epoch * (options.epochs - options.head_epochs)
    if updates == 0:
        return None
    warmup = min(updates - 1, math.ceil(updates * options.warmup_ratio))
    if options.schedule == "warmup_constant":
        return get_constant_schedule_with_warmup(optimizer, warmup)
    if options.schedule == "cosine":
        return get_cosine_schedule_with_warmup(optimizer, warmup, updates)
    return get_linear_schedule_with_warmup(optimizer, warmup, updates)


def run_train(options) -> list[dict]:
    if options.stop_after_epoch is not None and options.stop_after_epoch > options.epochs:
        raise ValueError("--stop-after-epoch cannot exceed --epochs")
    if options.snapshot_epoch is not None and options.snapshot_epoch > options.epochs:
        raise ValueError("--snapshot-epoch cannot exceed --epochs")
    if options.last_state_only and (options.no_state or options.metrics_only or options.init_checkpoint is not None):
        raise ValueError("--last-state-only requires a fresh or resumed pretrained run with state enabled")
    if not math.isfinite(options.learning_rate) or options.learning_rate <= 0:
        raise ValueError("Learning rate must be finite and positive")
    if not math.isfinite(options.weight_decay) or options.weight_decay < 0:
        raise ValueError("--weight-decay must be finite and non-negative")
    if options.head_epochs > options.epochs:
        raise ValueError("--head-epochs cannot exceed --epochs")
    if options.head_epochs and (not math.isfinite(options.head_learning_rate) or options.head_learning_rate <= 0):
        raise ValueError("Head learning rate must be finite and positive")
    if options.fine_tuning_head_rate is not None and (
        not math.isfinite(options.fine_tuning_head_rate) or options.fine_tuning_head_rate <= 0
    ):
        raise ValueError("--fine-tuning-head-rate must be finite and positive")
    if options.validate_on_train and (not options.metrics_only or options.gate_best or options.validation_limit):
        raise ValueError("--validate-on-train is a metrics-only diagnostic")
    if not 0 <= options.warmup_ratio < 1:
        raise ValueError("--warmup-ratio must be in [0, 1)")
    if not 0 < options.feature_learning_rate_scale <= 1:
        raise ValueError("--feature-learning-rate-scale must be in (0, 1]")
    if not 0 <= options.speed_probability <= 1:
        raise ValueError("--speed-probability must be in [0, 1]")
    if options.encoder == "frozen" and options.feature_learning_rate_scale != 1.0:
        raise ValueError("--feature-learning-rate-scale requires --encoder unfrozen")
    if options.resume and (options.no_state or options.metrics_only):
        raise ValueError("--resume requires saved training state")
    if options.init_checkpoint is not None and (options.head_epochs or options.metrics_only):
        raise ValueError("--init-checkpoint requires --head-epochs 0 and checkpoint saving")
    if options.adapter_only and (options.init_checkpoint is None or options.top_layers is not None
                                 or options.encoder != "frozen" or options.gate_best):
        raise ValueError("--adapter-only requires an initial checkpoint and a frozen backbone")
    directory = options.output
    state = directory / "last.pt"
    if options.resume and not state.is_file():
        raise FileNotFoundError(state)
    if not options.resume and directory.exists() and any(directory.iterdir()):
        raise ValueError(f"{directory}: choose an empty output directory or use --resume")

    device = select_device(options.device)
    if options.precision == "fp16" and device.type != "cuda":
        raise ValueError("--precision fp16 requires CUDA")
    splits = read_manifest(options.manifest)
    train = AudioSet(splits["train"], options.train_limit, options.seed)
    validation = train if options.validate_on_train else AudioSet(splits["validation"], options.validation_limit, options.seed)
    tokenizer = CTCTokenizer.load(options.tokenizer)
    revision = options.revision or MODEL_REVISIONS.get(options.model)
    settings = run_settings(options, device, tokenizer, revision, {"train": len(train), "validation": len(validation)})
    directory.mkdir(parents=True, exist_ok=True)
    settings_file = directory / "run.json"
    if options.resume and json.loads(settings_file.read_text()) != settings:
        raise ValueError(f"{settings_file}: configuration changed since the saved run")

    torch.manual_seed(options.seed)
    if options.init_checkpoint is None:
        model, features = load_pretrained(options.model, revision, tokenizer)
    else:
        model, features, original_tokenizer = load_checkpoint(options.init_checkpoint)
        if (original_tokenizer.vocab != tokenizer.vocab
                or original_tokenizer.normalization_preset != tokenizer.normalization_preset):
            raise ValueError("Initial checkpoint tokenizer does not match the training tokenizer")
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    if options.frozen_eval:
        model.config.layerdrop = 0.0
    model.to(device)
    collate = Collate(features, tokenizer, options.pad_samples)
    valid_batches = make_loader(validation, options, collate)
    diagnostic = bool(options.monitor_train or options.validate_on_train or options.gate_best or options.robust_stop)
    train_monitor = None
    if options.monitor_train and not options.validate_on_train:
        train_monitor = make_loader(AudioSet(train.records, options.monitor_train, options.seed), options, collate)
    if options.validate_on_train:
        for record in train.records:
            labels = tokenizer.encode(record.text, unknown="error")
            if not labels or tokenizer.blank_id in labels:
                raise ValueError(f"{record.record_id}: empty or invalid CTC targets")
        sample = collate([train[0]])
        if int(sample.mask.sum()) != len(train[0][1]) or model.config.pad_token_id != tokenizer.blank_id:
            raise ValueError("Diagnostic attention mask or CTC blank does not match the training input")
        tracked = (model.lm_head.bias, next(model.wav2vec2.encoder.layers[-1].parameters()))
        initial_parameters = [p.detach().cpu().clone() for p in tracked]
    best = directory / "best"
    save_best = not (options.metrics_only or options.last_state_only)
    if save_best:
        best.mkdir(exist_ok=True)
    history = []
    previous = None
    history_file = directory / "history.json"
    initial_file = directory / "initial_validation.json"
    if options.resume:
        previous = torch.load(state, map_location="cpu", weights_only=True)
        history = previous["history"]
        if options.top_layers is not None or options.adapter_only:
            configure_trainable(model, options, len(history) <= options.head_epochs)
            expected = {name for name, param in model.named_parameters() if param.requires_grad}
            if expected != previous["model"].keys():
                raise ValueError("Saved partial checkpoint does not match the trainable parameters")
        model.load_state_dict(previous["model"], strict=options.top_layers is None and not options.adapter_only)
        save_json(history_file, history)
    else:
        save_json(settings_file, settings)
        if options.validate_on_train:
            save_json(initial_file, validate(model, valid_batches, device, tokenizer, monitor=True))
        if options.init_checkpoint is not None:
            initial = {"epoch": 0, **validate(model, valid_batches, device, tokenizer)}
            if not all(math.isfinite(value) for value in initial.values()):
                raise ValueError(f"Non-finite initial validation metrics: {initial}")
            if not options.adapter_only:
                save_model(best, model, features, tokenizer)
            save_json(initial_file, initial)
            print(json.dumps(initial), flush=True)
    head_only = len(history) < options.head_epochs
    optimizer = make_optimizer(model, options, head_only)
    scheduler = make_schedule(optimizer, options, head_only, len(train))
    scaler = (torch.amp.GradScaler("cuda", init_scale=1024.0 if options.frozen_eval else 65536.0)
              if options.precision == "fp16" else None)
    # The encoder starts with a fresh optimizer on the first fine-tuning epoch.
    if previous is not None and head_only == (len(history) <= options.head_epochs):
        optimizer.load_state_dict(previous["optimizer"])
        if scheduler is not None:
            scheduler.load_state_dict(previous["scheduler"])
    if previous is not None and scaler is not None:
        scaler.load_state_dict(previous["scaler"])
    del previous

    include_initial = options.init_checkpoint is not None and not options.adapter_only
    selection = [json.loads(initial_file.read_text()), *history] if include_initial else history
    best_rows = [row for row in selection if not options.gate_best or has_learned_words(row)]
    best_key = min(map(metric_key, best_rows), default=(math.inf, math.inf, math.inf))
    def stop_reason():
        settings = (history, options.head_epochs, options.min_fine_tuning_epochs, options.patience)
        if options.robust_stop:
            return refinement_stop_reason(*settings)
        return "validation_plateau" if validation_plateau(*settings, gate_best=options.gate_best) else None

    stopped = stop_reason()
    endpoint = options.stop_after_epoch or options.epochs
    for epoch in range(len(history) + 1, endpoint + 1):
        if stopped:
            break
        epoch_start = perf_counter()
        if diagnostic and device.type == "cuda":
            torch.cuda.reset_peak_memory_stats(device)
        if head_only and epoch > options.head_epochs:
            head_only = False
            optimizer = make_optimizer(model, options, head_only)
            scheduler = make_schedule(optimizer, options, head_only, len(train))
        trainable = sum(parameter.numel() for parameter in model.wav2vec2.feature_extractor.parameters()
                        if parameter.requires_grad)
        torch.manual_seed(options.seed + epoch)
        speed = None
        if options.speed_probability and not head_only:
            speed = SpeedPerturbation(options.speed_probability, options.seed + epoch,
                                      model.config.conv_kernel, model.config.conv_stride)
        train_collate = Collate(features, tokenizer, options.pad_samples, speed=speed) if speed else collate
        batches = make_loader(train, options, train_collate, options.seed + epoch)
        start_lr = optimizer.param_groups[0]["lr"]
        rates = {group.get("name", "head" if head_only else "shared"): group["lr"]
                 for group in optimizer.param_groups}
        step_metrics = (dict(optimizer_attempts=0, overflow_steps=0, max_head_grad_norm=0.0,
                             max_backbone_grad_norm=0.0) if diagnostic else None)
        train_loss = train_epoch(
            model, batches, optimizer, device, options.accumulation, head_only=head_only, scheduler=scheduler,
            scaler=scaler, frozen_eval=options.frozen_eval, diagnostics=step_metrics,
        )
        metrics = validate(model, valid_batches, device, tokenizer, monitor=diagnostic)
        row = {"epoch": epoch, "train_loss": train_loss, **metrics, "feature_parameters": trainable}
        if options.top_layers is not None or options.adapter_only:
            row["trainable_parameters"] = sum(p.numel() for p in model.parameters() if p.requires_grad)
        if options.speed_probability:
            row["augmented_utterances"] = speed.applied if speed else 0
        if options.head_epochs:
            row["head_only"] = head_only
        if scheduler is not None:
            row.update(learning_rate_start=start_lr, next_learning_rate=optimizer.param_groups[0]["lr"])
        if not all(math.isfinite(row[name]) for name in ("train_loss", "loss", "wer", "cer")):
            raise ValueError(f"Non-finite metrics at epoch {epoch}: {row}")
        if diagnostic:
            row.update(step_metrics, learning_rates=rates)
            row["next_learning_rates"] = {
                group.get("name", "head" if head_only else "shared"): group["lr"]
                for group in optimizer.param_groups
            }
            if train_monitor is not None:
                row["train_monitor"] = validate(model, train_monitor, device, tokenizer, monitor=True)
            if options.validate_on_train:
                row["weight_delta"] = {
                    name: (parameter.detach().cpu() - initial_weight).norm().item()
                    for name, parameter, initial_weight in zip(("head", "backbone"), tracked, initial_parameters)
                }
            if device.type == "cuda":
                row["peak_vram_mib"] = torch.cuda.max_memory_allocated(device) / 1024**2
            row["epoch_seconds"] = perf_counter() - epoch_start
        history.append(row)
        if epoch == options.snapshot_epoch:
            snapshot = directory / f"epoch-{epoch}" / "best"
            snapshot.mkdir(parents=True, exist_ok=True)
            save_model(snapshot, model, features, tokenizer)
        eligible = not options.gate_best or has_learned_words(row)
        if save_best and eligible and metric_key(row) < best_key:
            best_key = metric_key(row)
            save_model(best, model, features, tokenizer)
        if not options.no_state and not options.metrics_only:
            save_state(state, model, optimizer, history, scheduler=scheduler, scaler=scaler,
                       trainable_only=options.top_layers is not None or options.adapter_only)
        save_json(history_file, history)
        print(json.dumps(row), flush=True)
        stopped = stop_reason()
    if diagnostic or options.patience or options.last_state_only:
        eligible_rows = [row for row in history if not options.gate_best or has_learned_words(row)]
        if include_initial and not options.gate_best:
            eligible_rows.insert(0, json.loads(initial_file.read_text()))
        best_row = min(eligible_rows, key=metric_key, default=None)
        save_json(directory / "training_summary.json", {
            "selected_epoch": best_row["epoch"] if best_row is not None else None,
            "epochs_completed": len(history), "max_epochs": options.epochs,
            "stop": stopped or ("maximum_epochs" if len(history) >= options.epochs else "stage_limit"),
        })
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
