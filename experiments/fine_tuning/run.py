from copy import copy
import json

import torch

from src.preprocessing.audio_loader import AudioLoadError
from src.training.callbacks import metric_key
from src.training.save_checkpoint import save_json
from src.training.train import make_parser, run_train, select_device


RATES = (3e-5, 1e-4, 1e-5)


def run_case(options, name: str, rate: float, encoder: str) -> dict:
    case = copy(options)
    case.output = options.output / name
    case.learning_rate = rate
    case.encoder = encoder
    print(f"{name}: learning rate={rate:g}, encoder={encoder}", flush=True)
    history = run_train(case)
    if select_device(options.device).type == "mps":
        torch.mps.empty_cache()
    fine_tuning = (row for row in history if row["epoch"] > case.head_epochs)
    return {"run": name, "learning_rate": rate, "encoder": encoder, **min(fine_tuning, key=metric_key)}


def run_matrix(options) -> dict:
    if options.output.exists() and any(options.output.iterdir()):
        raise ValueError(f"{options.output}: choose an empty directory for the experiment")
    if options.resume or options.test:
        raise ValueError("Run --resume or --test through src.training.train with the individual run directory")
    if options.head_epochs >= options.epochs:
        raise ValueError("E2/E3 needs at least one epoch after CTC head training")
    options.output.mkdir(parents=True, exist_ok=True)
    results = {"e2": [], "e3": []}
    summary = options.output / "results.json"
    for rate in RATES:
        results["e2"].append(run_case(options, f"e2-{rate:g}", rate, "frozen"))
        save_json(summary, results)
    frozen = min(results["e2"], key=metric_key)
    results["e3"].append(frozen)
    save_json(summary, results)
    results["e3"].append(run_case(options, "e3-unfrozen", frozen["learning_rate"], "unfrozen"))
    results["selected"] = min(results["e3"], key=metric_key)["run"]
    save_json(summary, results)
    return results


def main() -> None:
    parser = make_parser()
    parser.description = "Run E2 (learning rate) and E3 (feature encoder) on fixed splits"
    try:
        print(json.dumps(run_matrix(parser.parse_args()), ensure_ascii=False, indent=2))
    except (AudioLoadError, ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
