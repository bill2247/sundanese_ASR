import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from time import perf_counter

import numpy as np
import torch

from ..models.model_config import SAMPLE_RATE
from ..models.wav2vec_ctc import decode_batch
from ..preprocessing.audio_loader import AudioLoadError, load_wav
from ..preprocessing.normalize_audio import AudioNormalizationConfig, normalize_signal
from ..preprocessing.resample_audio import resample, to_mono
from .load_model import LoadedModel, add_model_arguments, load_model


class InferenceError(ValueError):
    """Input audio cannot be transcribed (empty, too short, wrong shape or format)."""


@dataclass
class Transcription:
    text: str
    duration_seconds: float
    inference_seconds: float
    device: str
    path: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def to_float(waveform: np.ndarray) -> np.ndarray:
    """Integer PCM arrays (e.g. int16 from a microphone) are scaled to [-1, 1]."""
    waveform = np.asarray(waveform)
    if np.issubdtype(waveform.dtype, np.integer):
        return waveform.astype(np.float32) / float(-np.iinfo(waveform.dtype).min)
    if not np.issubdtype(waveform.dtype, np.floating):
        raise InferenceError(f"Unsupported audio dtype {waveform.dtype}")
    return waveform.astype(np.float32, copy=False)


def prepare_audio(waveform: np.ndarray, sample_rate: int, preprocess: bool = True) -> np.ndarray:
    """Return a 1-D float32 signal at 16 kHz.

    ``waveform`` is 1-D or ``(channels, samples)``. With ``preprocess`` the signal goes through the
    same steps as the preprocessing pipeline (mono mean, resample, DC removal and peak normalization).
    Without it the input must already be preprocessed 16 kHz mono audio, as in data/preprocessed/audio.
    """
    signal = to_float(waveform)
    if signal.ndim not in (1, 2) or signal.size == 0:
        raise InferenceError(f"Expected non-empty 1-D or (channels, samples) audio, got shape {signal.shape}")
    if not np.isfinite(signal).all():
        raise InferenceError("Audio contains NaN or infinite samples")
    if preprocess:
        signal = resample(to_mono(signal), sample_rate, SAMPLE_RATE)
        signal, _ = normalize_signal(signal, SAMPLE_RATE, AudioNormalizationConfig())
    else:
        if sample_rate != SAMPLE_RATE or (signal.ndim == 2 and signal.shape[0] != 1):
            raise InferenceError(f"Without preprocessing the audio must be 16 kHz mono, got {sample_rate} Hz "
                                 f"with shape {signal.shape}")
        signal = signal.reshape(-1)
    return signal


def frame_count(model, samples: int) -> int:
    for kernel, stride in zip(model.config.conv_kernel, model.config.conv_stride):
        samples = (samples - kernel) // stride + 1
    return samples


@torch.inference_mode()
def transcribe_signals(loaded: LoadedModel, signals: list[np.ndarray]) -> list[str]:
    """Decode prepared 16 kHz signals in one padded forward pass, as src.training does for a batch."""
    for signal in signals:
        if frame_count(loaded.model, len(signal)) < 1:
            raise InferenceError(f"Audio too short for the model: {len(signal) / SAMPLE_RATE:.3f} s")
    encoded = loaded.features(
        signals, sampling_rate=SAMPLE_RATE, padding=True, return_attention_mask=True, return_tensors="pt"
    )
    lengths = encoded.attention_mask.sum(dim=-1)
    for kernel, stride in zip(loaded.model.config.conv_kernel, loaded.model.config.conv_stride):
        lengths = (lengths - kernel) // stride + 1
    # wav2vec2-base (group norm) was trained without an attention mask; padded positions are zeros.
    mask = encoded.attention_mask.to(loaded.device) if loaded.model.config.feat_extract_norm == "layer" else None
    logits = loaded.model(encoded.input_values.to(loaded.device), attention_mask=mask).logits
    return decode_batch(logits, lengths, loaded.tokenizer)


def transcribe_array(
    loaded: LoadedModel, waveform: np.ndarray, sample_rate: int, preprocess: bool = True, path: str = ""
) -> Transcription:
    start = perf_counter()
    signal = prepare_audio(waveform, sample_rate, preprocess)
    text = transcribe_signals(loaded, [signal])[0]
    return Transcription(text, round(len(signal) / SAMPLE_RATE, 6), perf_counter() - start, str(loaded.device), path)


def transcribe_file(loaded: LoadedModel, path: Path, preprocess: bool = True) -> Transcription:
    audio = load_wav(path)
    return transcribe_array(loaded, audio.waveform, audio.sample_rate, preprocess, Path(path).as_posix())


def main() -> None:
    parser = argparse.ArgumentParser(description="Transcribe Sundanese WAV files with a fine-tuned checkpoint")
    parser.add_argument("audio", type=Path, nargs="+")
    add_model_arguments(parser)
    parser.add_argument("--no-preprocess", action="store_true",
                        help="input is already preprocessed 16 kHz mono audio (data/preprocessed/audio)")
    options = parser.parse_args()
    try:
        loaded = load_model(options.checkpoint, options.device, options.decoder)
        for path in options.audio:
            result = transcribe_file(loaded, path, not options.no_preprocess)
            print(json.dumps(result.to_dict(), ensure_ascii=False), flush=True)
    except (AudioLoadError, ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
