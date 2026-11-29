from copy import copy
import json

import torch

from src.preprocessing.audio_loader import AudioLoadError
from src.training.callbacks import metric_key
from src.training.save_checkpoint import save_json
from src.training.train import make_parser, run_train, select_device


RATES = (3e-5, 1e-4, 1e-5)
REFINED_RATES = (1e-5, 3e-5, 6e-5, 1e-4, 1.5e-4)


def run_case(
    options, name: str, rate: float, encoder: str, *,
    schedule: str, feature_scale: float = 1.0, speed_probability: float | None = None,
) -> dict:
    case = copy(options)
    case.output = options.output / name
    case.learning_rate = rate
    case.encoder = encoder
    case.schedule = schedule
    case.feature_learning_rate_scale = feature_scale
    if speed_probability is not None:
        case.speed_probability = speed_probability
    print(f"{name}: learning rate={rate:g}, schedule={schedule}, encoder={encoder}, "
          f"feature learning rate scale={feature_scale:g}, speed probability={case.speed_probability:g}", flush=True)
    history = run_train(case)
    if select_device(options.device).type == "mps":
        torch.mps.empty_cache()
    fine_tuning = (row for row in history if row["epoch"] > case.head_epochs)
    return {
        "run": name, "learning_rate": rate, "encoder": encoder, "schedule": schedule,
        "warmup_ratio": case.warmup_ratio if schedule == "linear" else 0.0,
        "feature_learning_rate_scale": feature_scale,
        **({"speed_probability": case.speed_probability} if case.speed_probability else {}),
        **min(fine_tuning, key=metric_key),
    }


def run_matrix(options, *, search_plan: str = "classic", speed_trial: float = 0.0) -> dict:
    if options.output.exists() and any(options.output.iterdir()):
        raise ValueError(f"{options.output}: choose an empty directory for the experiment")
    if options.resume or options.test:
        raise ValueError("Run --resume or --test through src.training.train with the individual run directory")
    if options.head_epochs >= options.epochs:
        raise ValueError("E2/E3 needs at least one epoch after CTC head training")
    if not 0 <= speed_trial <= 1 or (speed_trial and speed_trial == options.speed_probability):
        raise ValueError("--try-speed-probability must be in [0, 1] and differ from a nonzero control")
    options.output.mkdir(parents=True, exist_ok=True)
    refined = search_plan == "refined"
    if refined:
        options = copy(options)
        options.no_state = True
        options.metrics_only = True
    results = {"e2": [], "e3": [], "search_plan": search_plan}
    summary = options.output / "results.json"
    candidates = [(f"e2-{rate:g}", rate, options.schedule) for rate in RATES]
    if refined:
        candidates = [("e2-constant-0.0001", 1e-4, "constant")]
        candidates.extend((f"e2-linear-{rate:g}", rate, "linear") for rate in REFINED_RATES)
    for name, rate, schedule in candidates:
        results["e2"].append(run_case(options, name, rate, "frozen", schedule=schedule))
        save_json(summary, results)
    frozen = min(results["e2"], key=metric_key)
    results["e3"].append(frozen)
    save_json(summary, results)
    strategies = [("e3-unfrozen", 1.0)]
    if refined:
        strategies.append(("e3-unfrozen-low-lr", 0.1))
    for name, scale in strategies:
        results["e3"].append(run_case(
            options, name, frozen["learning_rate"], "unfrozen",
            schedule=frozen["schedule"], feature_scale=scale,
        ))
        save_json(summary, results)
    winner = min(results["e3"], key=metric_key)
    results["selected"] = winner["run"]
    if speed_trial:
        save_json(summary, results)
        augmented = run_case(
            options, "speed-perturbation", winner["learning_rate"], winner["encoder"],
            schedule=winner["schedule"], feature_scale=winner["feature_learning_rate_scale"],
            speed_probability=speed_trial,
        )
        results["augmentation"] = [winner, augmented]
        results["augmentation_selected"] = min(results["augmentation"], key=metric_key)["run"]
    save_json(summary, results)
    return results


def main() -> None:
    parser = make_parser()
    parser.description = "Run E2 (learning rate) and E3 (feature encoder) on fixed splits"
    parser.add_argument("--search-plan", choices=("classic", "refined"), default="classic",
                        help="refined adds the linear schedule and lower convolutional learning rate")
    parser.add_argument("--try-speed-probability", type=float, default=0.0,
                        help="compare the selected configuration against this speed augmentation probability")
    options = parser.parse_args()
    try:
        results = run_matrix(options, search_plan=options.search_plan, speed_trial=options.try_speed_probability)
        print(json.dumps(results, ensure_ascii=False, indent=2))
    except (AudioLoadError, ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
