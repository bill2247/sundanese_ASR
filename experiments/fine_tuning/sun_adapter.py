"""Adapt the published Sundanese MMS language head on the project's training split."""

from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import torch

from experiments.error_analysis.predict_comparisons import BASELINE, BASELINE_REVISION, LANGUAGE, load_sundanese_baseline
from src.data.dataset_statistics import sha256_file
from src.tokenizer.tokenizer import CTCTokenizer
from src.training import train
from src.training.batches import AudioSet, Collate, read_manifest
from src.training.callbacks import metric_key
from src.training.save_checkpoint import save_json, save_model
from src.training.trainer import validate


def extend_training_vocabulary(model, tokenizer, records):
    missing = sorted(set().union(*(tokenizer.unknown_characters(record.text) for record in records)))
    if not missing:
        return tokenizer, missing
    vocab = dict(tokenizer.vocab)
    vocab.update({character: len(tokenizer.vocab) + index for index, character in enumerate(missing)})
    old_head = model.lm_head
    new_head = torch.nn.Linear(old_head.in_features, len(vocab), device=old_head.weight.device,
                               dtype=old_head.weight.dtype)
    with torch.no_grad():
        new_head.weight.normal_(mean=0, std=model.config.initializer_range)
        new_head.bias.zero_()
        new_head.weight[:len(tokenizer)].copy_(old_head.weight)
        new_head.bias[:len(tokenizer)].copy_(old_head.bias)
    model.lm_head = new_head
    model.config.vocab_size = len(vocab)
    extended = CTCTokenizer(vocab, tokenizer.pad_token, tokenizer.unk_token, tokenizer.word_delimiter_token)
    return extended, missing


def run(options):
    records = read_manifest(options.manifest)
    device = train.select_device(options.device)
    options.output.mkdir(parents=True, exist_ok=True)
    initial = options.scratch / "sun-initial"
    initial.mkdir(parents=True, exist_ok=True)
    baseline_path = initial / "reference.json"
    protocol = {"manifest_sha256": sha256_file(options.manifest), "revision": BASELINE_REVISION,
                "seed": options.seed, "batch_size": options.batch_size, "language": LANGUAGE}
    if not baseline_path.is_file():
        with TemporaryDirectory(prefix="mms-all-", dir=options.scratch) as cache:
            processor, model = load_sundanese_baseline(Path(cache), torch.device("cpu"))
            hf_tokenizer = processor.tokenizer
            tokenizer = CTCTokenizer(hf_tokenizer.get_vocab(), hf_tokenizer.pad_token,
                                     hf_tokenizer.unk_token, hf_tokenizer.word_delimiter_token)
            if tokenizer.blank_id != model.config.pad_token_id:
                raise ValueError("The Sundanese adapter and tokenizer have different blank IDs")
            validation = train.make_loader(AudioSet(records["validation"], None, options.seed), options,
                                           Collate(processor.feature_extractor, tokenizer))
            before = validate(model.to(device), validation, device, tokenizer, monitor=True)
            torch.manual_seed(options.seed)
            extended, new_characters = extend_training_vocabulary(model, tokenizer, records["train"])
            model.config.apply_spec_augment = False
            save_model(initial, model.cpu(), processor.feature_extractor, extended)
            del model
            save_json(baseline_path, {"protocol": protocol, "validation_before": before, "added_train_characters": new_characters,
                                      "baseline_vocab_size": len(tokenizer), "adapted_vocab_size": len(extended)})
    baseline = json.loads(baseline_path.read_text())
    if baseline["protocol"] != protocol:
        raise ValueError("Cached Sundanese initialization uses a different protocol")
    save_json(options.output / "reference.json", baseline)
    # Separate original inference and training so CUDA storage from initialization can be reclaimed.
    if device.type == "cuda":
        torch.cuda.empty_cache()
    args = [
        "--manifest", options.manifest, "--output", options.output / "model",
        "--model", BASELINE, "--revision", BASELINE_REVISION, "--init-checkpoint", initial,
        "--tokenizer", initial, "--adapter-only", "--frozen-eval", "--seed", options.seed,
        "--device", options.device, "--precision", options.precision, "--learning-rate", 1e-4,
        "--batch-size", options.batch_size, "--accumulation", options.accumulation,
        "--epochs", 30, "--patience", 7, "--min-fine-tuning-epochs", 5, "--robust-stop", "--monitor-train", 32,
    ]
    target = options.output / "model"
    if (target / "last.pt").is_file():
        args.append("--resume")
    settings = train.make_parser().parse_args(list(map(str, args)))
    history = train.run_train(settings)
    selected = min(history, key=metric_key)
    result = {**baseline, "validation_after": selected, "revision": BASELINE_REVISION, "language": LANGUAGE}
    save_json(options.output / "comparison.json", result)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--device", choices=("auto", "cpu", "mps", "cuda"), default="cuda")
    parser.add_argument("--precision", choices=("fp32", "fp16"), default="fp16")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--batch-size", type=train.positive, default=1)
    parser.add_argument("--accumulation", type=train.positive, default=2)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
