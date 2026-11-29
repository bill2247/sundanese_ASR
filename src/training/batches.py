import csv
from dataclasses import dataclass
from pathlib import Path
from random import Random

import torch
from torch import Tensor
from torch.utils.data import Dataset
from transformers import Wav2Vec2FeatureExtractor

from ..models.model_config import SAMPLE_RATE
from ..preprocessing.audio_loader import load_wav
from ..preprocessing.resample_audio import resample
from ..tokenizer.build_vocabulary import ctc_min_frames
from ..tokenizer.tokenizer import CTCTokenizer


SPLITS = ("train", "validation", "test")
FIELDS = ("record_id", "speaker_id", "split", "processed_audio_path", "sample_rate", "transcript_normalized")
SPEED_PERCENTAGES = (95, 105)


@dataclass(frozen=True)
class Utterance:
    record_id: str
    path: Path
    text: str


@dataclass
class Batch:
    audio: Tensor
    mask: Tensor
    labels: Tensor
    target_lengths: Tensor
    minimum_frames: Tensor
    records: list[Utterance]


def read_manifest(path: Path) -> dict[str, list[Utterance]]:
    splits: dict[str, list[Utterance]] = {split: [] for split in SPLITS}
    speakers: dict[str, str] = {}
    seen: set[str] = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        missing = set(FIELDS).difference(reader.fieldnames or ())
        if missing:
            raise ValueError(f"{path}: missing fields {', '.join(sorted(missing))}")
        for number, row in enumerate(reader, start=2):
            if any(not row[field] or not row[field].strip() for field in FIELDS):
                raise ValueError(f"{path}:{number}: incomplete training record")
            record_id, speaker, split = (row[field].strip() for field in FIELDS[:3])
            if record_id in seen or split not in splits or row["sample_rate"].strip() != str(SAMPLE_RATE):
                raise ValueError(f"{path}:{number}: invalid record ID, split, or sample rate")
            if speakers.setdefault(speaker, split) != split:
                raise ValueError(f"{path}:{number}: speaker {speaker} appears in multiple splits")
            seen.add(record_id)
            splits[split].append(Utterance(
                record_id, path.parent / row["processed_audio_path"], row["transcript_normalized"].strip()
            ))
    return splits


class AudioSet(Dataset):
    def __init__(self, records: list[Utterance], limit: int | None, seed: int):
        if not records:
            raise ValueError("Selected split has no records")
        self.records = Random(seed).sample(records, limit) if limit and limit < len(records) else records

    def __len__(self) -> int:
        return len(self.records)

    def __getitem__(self, index: int):
        record = self.records[index]
        audio = load_wav(record.path, record.record_id)
        if (audio.sample_rate, audio.num_channels, audio.bit_depth) != (SAMPLE_RATE, 1, 16):
            raise ValueError(f"{record.path}: expected a 16 kHz mono PCM16 WAV")
        return record, audio.waveform[0]


class SpeedPerturbation:
    def __init__(self, probability: float, seed: int, kernels, strides):
        self.probability = probability
        self.random = Random(seed)
        self.receptive_field = 1
        self.frame_stride = 1
        for kernel, stride in zip(kernels, strides, strict=True):
            self.receptive_field += (kernel - 1) * self.frame_stride
            self.frame_stride *= stride
        self.applied = 0

    def __call__(self, signal, minimum_frames: int):
        if self.random.random() >= self.probability:
            return signal
        speed = self.random.choice(SPEED_PERCENTAGES)
        output_length = (len(signal) * 100 + speed - 1) // speed
        minimum_samples = self.receptive_field + (minimum_frames - 1) * self.frame_stride
        if output_length < minimum_samples:
            return signal
        self.applied += 1
        return resample(signal, speed, 100)


class Collate:
    def __init__(self, features: Wav2Vec2FeatureExtractor, tokenizer: CTCTokenizer, pad_samples: int | None = None,
                 *, speed: SpeedPerturbation | None = None):
        self.features = features
        self.pad_samples = pad_samples
        self.tokenizer = tokenizer
        self.speed = speed

    def __call__(self, samples) -> Batch:
        records, signals = zip(*samples)
        labels = [self.tokenizer.encode(record.text) for record in records]
        minimum_frames = [ctc_min_frames(row) for row in labels]
        if self.speed is not None:
            signals = tuple(self.speed(signal, minimum) for signal, minimum in zip(signals, minimum_frames))
        encoded = self.features(
            list(signals), sampling_rate=SAMPLE_RATE, padding=True, pad_to_multiple_of=self.pad_samples,
            return_attention_mask=True, return_tensors="pt"
        )
        return Batch(
            audio=encoded.input_values,
            mask=encoded.attention_mask,
            labels=torch.tensor([label for row in labels for label in row], dtype=torch.long),
            target_lengths=torch.tensor([len(row) for row in labels], dtype=torch.long),
            minimum_frames=torch.tensor(minimum_frames, dtype=torch.long),
            records=list(records),
        )
