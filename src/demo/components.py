"""Demo logic kept free of Gradio so it can be tested and reused."""

import csv
from pathlib import Path

import numpy as np

from ..inference.load_model import LoadedModel
from ..inference.transcribe import InferenceError, transcribe_array


EMPTY_TEXT = "(model tidak menghasilkan teks)"


def gradio_audio(value) -> tuple[np.ndarray, int]:
    """Convert Gradio's ``(sample_rate, data)`` with data ``(samples,)`` or ``(samples, channels)``."""
    if value is None:
        raise InferenceError("Belum ada audio. Unggah berkas WAV atau rekam dari mikrofon.")
    sample_rate, data = value
    data = np.asarray(data)
    if data.size == 0:
        raise InferenceError("Audio kosong. Unggah WAV atau rekam ulang.")
    return (data.T if data.ndim == 2 else data), int(sample_rate)


def transcribe(loaded: LoadedModel, value) -> tuple[str, str]:
    waveform, sample_rate = gradio_audio(value)
    result = transcribe_array(loaded, waveform, sample_rate)
    rtf = result.inference_seconds / result.duration_seconds
    details = (
        f"| Durasi audio | Waktu inferensi | RTF | Perangkat |\n"
        f"| --- | --- | --- | --- |\n"
        f"| {result.duration_seconds:.2f} s | {result.inference_seconds:.2f} s | {rtf:.3f} | {result.device} |"
    )
    return result.text or EMPTY_TEXT, details


def warm_up(loaded: LoadedModel, seconds: float = 3.0, runs: int = 2) -> None:
    """Run the model on silence so the first real request is not slowed by one-time initialization."""
    silence = np.zeros(int(seconds * 16_000), dtype=np.float32)
    for _ in range(runs):
        transcribe_array(loaded, silence, 16_000, preprocess=False)


def model_card(loaded: LoadedModel) -> str:
    info = loaded.info()
    return (
        f"**Checkpoint:** `{info['checkpoint']}` · **Perangkat:** {info['device']} · "
        f"**Decoding:** {info['decoding']} · **Normalisasi teks:** `{info['normalization_preset']}`"
    )


def example_audio(manifest: Path, split: str = "test", count: int = 3) -> list[list[str]]:
    """A few preprocessed test utterances, if they exist locally, with their reference transcripts."""
    if not manifest.is_file():
        return []
    with manifest.open(encoding="utf-8-sig", newline="") as stream:
        rows = [row for row in csv.DictReader(stream) if row.get("split") == split]
    examples = []
    for row in sorted(rows, key=lambda row: float(row.get("duration_seconds") or 0))[len(rows) // 2:]:
        path = manifest.parent / row["processed_audio_path"]
        if path.is_file():
            examples.append([path.as_posix(), row["transcript_normalized"]])
        if len(examples) == count:
            break
    return examples
