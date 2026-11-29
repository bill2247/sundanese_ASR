"""Generate held-out predictions for the external ASR and audio preprocessing comparisons."""

from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory

import torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

from src.data.dataset_statistics import read_csv, sha256_file
from src.inference.load_model import load_model
from src.inference.transcribe import transcribe_signals
from src.models.model_config import SAMPLE_RATE
from src.preprocessing.audio_loader import AudioLoadError, load_audio
from src.preprocessing.resample_audio import resample, to_mono
from src.training.batches import AudioSet, read_manifest
from src.training.save_checkpoint import save_json
from src.training.train import select_device


BASELINE = "facebook/mms-1b-all"
BASELINE_REVISION = "3d33597edbdaaba14a8e858e2c8caa76e3cec0cd"
LANGUAGE = "sun"


def load_sundanese_baseline(cache: Path, device: torch.device):
    processor = Wav2Vec2Processor.from_pretrained(
        BASELINE, revision=BASELINE_REVISION, target_lang=LANGUAGE, cache_dir=cache,
    )
    model = Wav2Vec2ForCTC.from_pretrained(
        BASELINE, revision=BASELINE_REVISION, cache_dir=cache, use_safetensors=True,
    )
    model.load_adapter(LANGUAGE, revision=BASELINE_REVISION, cache_dir=cache, use_safetensors=True)
    if processor.tokenizer.target_lang != model.target_lang or processor.tokenizer.vocab_size != model.config.vocab_size:
        raise ValueError("Sundanese CTC vocabulary and adapter do not match")
    return processor, model.to(device).eval()


@torch.inference_mode()
def predict_baseline(records, device_name: str):
    device = select_device(device_name)
    with TemporaryDirectory(prefix="asr-e1-model-") as temp:
        processor, model = load_sundanese_baseline(Path(temp), device)
        predictions = []
        for record, signal in AudioSet(records, None, 0):
            tensors = processor(signal, sampling_rate=SAMPLE_RATE, return_tensors="pt").to(device)
            frame_ids = model(**tensors).logits.argmax(dim=-1).cpu()
            predictions.append({"record_id": record.record_id, "prediction": processor.batch_decode(frame_ids)[0]})
    return predictions, {"model": BASELINE, "revision": BASELINE_REVISION, "language": LANGUAGE,
                         "adapted_to_project_data": False, "audio_preprocessing": "project"}


@torch.inference_mode()
def predict_without_audio_normalization(records, checkpoint, raw_manifest, data_root, device_name):
    raw_test = {row["record_id"]: row for row in read_csv(raw_manifest)[1] if row["split"] == "test"}
    if any(record.record_id not in raw_test for record in records):
        raise ValueError("A processed test record is missing from the raw test manifest")
    loaded = load_model(checkpoint, device_name)
    predictions = []
    for record in records:
        row = raw_test[record.record_id]
        audio = load_audio(row["audio_path"], data_root, record.record_id)
        signal = resample(to_mono(audio.waveform), audio.sample_rate, SAMPLE_RATE)
        text, = transcribe_signals(loaded, [signal])
        predictions.append({"record_id": record.record_id, "prediction": text})
    return predictions, {"checkpoint": str(loaded.checkpoint), "audio_preprocessing": "mono and 16 kHz only"}


def main():
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--baseline", action="store_true")
    mode.add_argument("--checkpoint", type=Path, help="project checkpoint for the audio normalization comparison")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--raw-manifest", type=Path)
    parser.add_argument("--data-root", type=Path)
    parser.add_argument("--device", choices=("auto", "cpu", "mps", "cuda"), default="auto")
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    if options.checkpoint is not None and (options.raw_manifest is None or options.data_root is None):
        parser.error("--checkpoint requires --raw-manifest and --data-root")
    try:
        records = read_manifest(options.manifest)["test"]
        if not records:
            raise ValueError("No records are available on the held-out test split")
        if options.baseline:
            predictions, protocol = predict_baseline(records, options.device)
        else:
            predictions, protocol = predict_without_audio_normalization(
                records, options.checkpoint, options.raw_manifest, options.data_root, options.device,
            )
        options.output.parent.mkdir(parents=True, exist_ok=True)
        save_json(options.output, {"predictions": predictions, "records": len(records), "split": "test",
                                   "manifest_sha256": sha256_file(options.manifest),
                                   "decoding": "greedy CTC", **protocol})
    except (AudioLoadError, OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{options.output} ({len(records)} test utterances)")


if __name__ == "__main__":
    main()
