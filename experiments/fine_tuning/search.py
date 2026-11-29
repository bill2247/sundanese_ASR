"""Compare fine-tuning settings one factor at a time using validation results."""

from copy import copy
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import torch
from transformers import Wav2Vec2Config

from src.models.model_config import MODEL_REVISIONS
from src.preprocessing.audio_loader import AudioLoadError
from src.tokenizer.tokenizer import CTCTokenizer
from src.training.batches import read_manifest
from src.training.callbacks import metric_key
from src.training.save_checkpoint import save_json
from src.training.train import make_parser, positive, run_settings, run_train, select_device

from .run import RATES


@dataclass(frozen=True)
class Candidate:
    learning_rate: float
    encoder: str
    top_layers: int
    schedule: str
    weight_decay: float
    speed_probability: float


def run_search(options, depths, speed_probability, weight_decay):
    if options.resume or options.test or options.init_checkpoint is not None:
        raise ValueError("Search requires fresh candidates from the same pretrained model")
    if not 0 <= options.head_epochs < options.epochs:
        raise ValueError("Search requires at least one epoch after CTC-head training")
    if options.top_layers is None or options.top_layers not in depths:
        raise ValueError("--top-layers must be one of the depth candidates")
    if not 0 <= speed_probability <= 1:
        raise ValueError("--try-speed-probability must be in [0, 1]")
    if not isfinite(weight_decay) or weight_decay < 0:
        raise ValueError("--try-weight-decay must be finite and non-negative")

    device = select_device(options.device)
    tokenizer = CTCTokenizer.load(options.tokenizer)
    revision = options.revision or MODEL_REVISIONS.get(options.model)
    config = Wav2Vec2Config.from_pretrained(options.model, revision=revision)
    if any(not 1 <= depth <= config.num_hidden_layers for depth in depths):
        raise ValueError(f"Depth candidates must be within the model's {config.num_hidden_layers} layers")
    splits = read_manifest(options.manifest)
    counts = {
        name: min(limit or len(splits[name]), len(splits[name]))
        for name, limit in (("train", options.train_limit), ("validation", options.validation_limit))
    }
    epochs = list(range(1, options.epochs + 1))
    trials = options.output / "trials"
    trials.mkdir(parents=True, exist_ok=True)
    summary_path = options.output / "results.json"
    summary = {
        "model": options.model, "revision": revision, "records": counts,
        "seed": options.seed, "epochs": options.epochs, "head_epochs": options.head_epochs,
        "device": torch.cuda.get_device_name(device) if device.type == "cuda" else str(device),
        "stages": {},
    }
    memo = {}

    def trial(candidate):
        if candidate in memo:
            return memo[candidate]
        settings = asdict(candidate)
        key = sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()[:12]
        directory = trials / key
        case = copy(options)
        case.metrics_only = case.no_state = True
        for name, value in settings.items():
            setattr(case, name, value)
        expected = run_settings(case, device, tokenizer, revision, counts)
        if directory.is_dir():
            previous = json.loads((directory / "run.json").read_text())
            history = json.loads((directory / "history.json").read_text())
            if previous != expected or [row["epoch"] for row in history] != epochs:
                raise ValueError(f"{directory}: cached trial protocol changed; choose a new run directory")
        else:
            print(json.dumps({"candidate": key, **settings}), flush=True)
            with TemporaryDirectory(prefix="trial-", dir=trials) as temp:
                case.output = Path(temp) / "complete"
                start = perf_counter()
                history = run_train(case)
                save_json(case.output / "timing.json", {"seconds": perf_counter() - start,
                                                       "device": summary["device"]})
                case.output.rename(directory)
        best = min((row for row in history if row["epoch"] > options.head_epochs), key=metric_key)
        timing = json.loads((directory / "timing.json").read_text())
        memo[candidate] = {
            "id": key, "parameters": settings, "best": best, "history": history,
            "seconds": timing["seconds"], "device": timing.get("device", "unrecorded"),
        }
        return memo[candidate]

    def stage(name, candidates):
        scored = [(candidate, trial(candidate)) for candidate in dict.fromkeys(candidates)]
        winner, result = min(scored, key=lambda item: metric_key(item[1]["best"]))
        summary["stages"][name] = {"candidates": [row for _, row in scored], "selected": result["id"]}
        save_json(summary_path, summary)
        return winner

    base = Candidate(options.learning_rate, "frozen", options.top_layers, options.schedule,
                     options.weight_decay, options.speed_probability)
    best_rate = stage("learning_rate", [replace(base, learning_rate=rate) for rate in RATES])
    best_cnn = stage("feature_encoder", [best_rate, replace(best_rate, encoder="unfrozen")])
    best_depth = stage("transformer_depth", [best_cnn, *(replace(best_cnn, top_layers=depth) for depth in depths)])
    other_schedule = "constant" if best_depth.schedule == "linear" else "linear"
    best_schedule = stage("schedule", [best_depth, replace(best_depth, schedule=other_schedule)])
    best_decay = stage("weight_decay", [best_schedule, replace(best_schedule, weight_decay=weight_decay)])
    best = stage("speed_augmentation", [best_decay, replace(best_decay, speed_probability=speed_probability)])
    summary["selected"] = memo[best]
    summary["unique_trials"] = len(memo)
    summary["training_seconds"] = sum(row["seconds"] for row in memo.values())
    save_json(summary_path, summary)
    return summary


def main():
    parser = make_parser()
    parser.description = __doc__
    parser.add_argument("--depth-candidates", nargs="+", type=positive, required=True)
    parser.add_argument("--try-speed-probability", type=float, default=0.5)
    parser.add_argument("--try-weight-decay", type=float, default=0.05)
    options = parser.parse_args()
    try:
        result = run_search(options, options.depth_candidates, options.try_speed_probability, options.try_weight_decay)
    except (AudioLoadError, OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps({"selected": result["selected"]["parameters"], "unique_trials": result["unique_trials"]}))


if __name__ == "__main__":
    main()
