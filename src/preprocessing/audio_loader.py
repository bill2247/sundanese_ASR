from __future__ import annotations

import csv
import wave
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Iterator

import numpy as np


MANIFEST_REQUIRED_COLUMNS = ("record_id", "audio_path")


class AudioLoadError(Exception):
    """An audio file could not be resolved or decoded.

    ``reason`` is one of: ``file_not_found``, ``ambiguous_path``,
    ``invalid_wav``, ``unsupported_format``, ``empty_audio``, ``read_error``.
    """

    def __init__(self, reason: str, path: str | Path, message: str, record_id: str = ""):
        self.reason = reason
        self.path = str(path)
        self.message = message
        self.record_id = record_id
        prefix = f"[{record_id}] " if record_id else ""
        super().__init__(f"{prefix}{reason}: {message} ({self.path})")

    def to_dict(self) -> dict[str, str]:
        return {"record_id": self.record_id, "path": self.path, "reason": self.reason, "message": self.message}


@dataclass
class AudioData:
    waveform: np.ndarray  # float32, (channels, samples)
    sample_rate: int
    num_channels: int
    bit_depth: int
    num_frames: int
    path: Path  # resolved path on disk
    record_id: str = ""
    source_audio_path: str = ""  # audio_path exactly as written in the manifest
    path_resolution: str = ""  # exact / case_insensitive / filename_search
    metadata: dict[str, str] = field(default_factory=dict, repr=False)

    @property
    def duration_seconds(self) -> float:
        return self.num_frames / self.sample_rate if self.sample_rate else 0.0


@lru_cache(maxsize=4096)
def _directory_index(directory: str) -> dict[str, tuple[str, ...]]:
    index: dict[str, list[str]] = {}
    for entry in Path(directory).iterdir():
        index.setdefault(entry.name.lower(), []).append(entry.name)
    return {key: tuple(sorted(names)) for key, names in index.items()}


@lru_cache(maxsize=64)
def _recursive_wav_index(directory: str) -> dict[str, tuple[Path, ...]]:
    index: dict[str, list[Path]] = {}
    for entry in Path(directory).rglob("*"):
        if entry.suffix.lower() == ".wav" and entry.is_file():
            index.setdefault(entry.name.lower(), []).append(entry)
    return {key: tuple(sorted(paths)) for key, paths in index.items()}


PATH_RESOLUTIONS = ("exact", "case_insensitive", "filename_search")


def locate_audio(audio_path: str | Path, data_root: str | Path = ".", record_id: str = "") -> tuple[Path, str]:
    relative = Path(str(audio_path).replace("\\", "/"))
    root = Path(data_root)
    if relative.is_absolute():
        base, parts = Path(relative.anchor), relative.parts[1:]
    else:
        base, parts = root, relative.parts
    candidate = base.joinpath(*parts)
    if candidate.is_file():
        return candidate, "exact"
    try:
        return _resolve_case_insensitive(base, parts, candidate, record_id), "case_insensitive"
    except AudioLoadError as error:
        if error.reason != "file_not_found" or len(parts) < 3:
            raise
        first_error = error

    search_dir = _resolve_case_insensitive(base, parts[:-2], candidate, record_id, expect_dir=True)
    matches = _recursive_wav_index(str(search_dir)).get(parts[-1].lower(), ())
    if not matches:
        raise AudioLoadError(
            "file_not_found", candidate,
            f"{first_error.message}; file name '{parts[-1]}' also not found anywhere under {search_dir}", record_id,
        )
    if len(matches) > 1:
        raise AudioLoadError(
            "ambiguous_path", candidate,
            f"file name '{parts[-1]}' occurs {len(matches)} times under {search_dir}: {', '.join(map(str, matches))}", record_id,
        )
    return matches[0], "filename_search"


def resolve_audio_path(audio_path: str | Path, data_root: str | Path = ".", record_id: str = "") -> Path:
    return locate_audio(audio_path, data_root, record_id)[0]


def _resolve_case_insensitive(
    current: Path, parts: tuple[str, ...], candidate: Path, record_id: str, expect_dir: bool = False
) -> Path:
    for part in parts:
        if not current.is_dir():
            raise AudioLoadError("file_not_found", candidate, f"parent directory does not exist: {current}", record_id)
        try:
            matches = _directory_index(str(current)).get(part.lower(), ())
        except OSError as error:
            raise AudioLoadError("read_error", candidate, f"cannot list {current}: {error}", record_id) from error
        if not matches:
            raise AudioLoadError("file_not_found", candidate, f"no entry named '{part}' (case-insensitive) in {current}", record_id)
        if len(matches) > 1:
            raise AudioLoadError("ambiguous_path", candidate, f"several entries match '{part}' in {current}: {', '.join(matches)}", record_id)
        current = current / matches[0]
    if expect_dir and not current.is_dir():
        raise AudioLoadError("file_not_found", candidate, f"audio directory does not exist: {current}", record_id)
    if not expect_dir and not current.is_file():
        raise AudioLoadError("file_not_found", candidate, "resolved path is not a file", record_id)
    return current


def decode_pcm(raw: bytes, sample_width: int, num_channels: int) -> np.ndarray:
    """Decode little-endian PCM bytes into float32 ``(channels, samples)``."""
    if sample_width == 1:
        flat = (np.frombuffer(raw, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
    elif sample_width == 2:
        flat = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    elif sample_width == 3:
        packed = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        values = packed[:, 0] | (packed[:, 1] << 8) | (packed[:, 2] << 16)
        values = (values ^ 0x800000) - 0x800000  # sign-extend 24-bit
        flat = values.astype(np.float32) / 8388608.0
    elif sample_width == 4:
        flat = (np.frombuffer(raw, dtype="<i4").astype(np.float64) / 2147483648.0).astype(np.float32)
    else:
        raise ValueError(f"unsupported PCM sample width: {sample_width} bytes")
    usable = len(flat) - (len(flat) % num_channels)
    # WAV frames are interleaved: [L0, R0, L1, R1, ...] -> (channels, samples)
    return np.ascontiguousarray(flat[:usable].reshape(-1, num_channels).T)


def load_wav(path: str | Path, record_id: str = "") -> AudioData:
    """Read a PCM WAV file without changing its sample rate or channels."""
    path = Path(path)
    if not path.is_file():
        raise AudioLoadError("file_not_found", path, "file does not exist", record_id)
    try:
        with wave.open(str(path), "rb") as wav:
            num_channels = wav.getnchannels()
            sample_width = wav.getsampwidth()
            sample_rate = wav.getframerate()
            num_frames = wav.getnframes()
            raw = wav.readframes(num_frames)
    except wave.Error as error:
        # The stdlib only reads integer PCM; IEEE float / compressed WAVs land here.
        reason = "unsupported_format" if "unknown format" in str(error) else "invalid_wav"
        raise AudioLoadError(reason, path, str(error), record_id) from error
    except EOFError as error:
        raise AudioLoadError("invalid_wav", path, f"truncated file: {error}", record_id) from error
    except OSError as error:
        raise AudioLoadError("read_error", path, str(error), record_id) from error

    if num_channels < 1 or sample_rate <= 0:
        raise AudioLoadError("invalid_wav", path, f"bad header: channels={num_channels}, sample_rate={sample_rate}", record_id)
    try:
        waveform = decode_pcm(raw, sample_width, num_channels)
    except ValueError as error:
        raise AudioLoadError("unsupported_format", path, str(error), record_id) from error
    if waveform.shape[1] == 0:
        raise AudioLoadError("empty_audio", path, "file contains no audio frames", record_id)
    return AudioData(
        waveform=waveform,
        sample_rate=sample_rate,
        num_channels=num_channels,
        bit_depth=sample_width * 8,
        num_frames=int(waveform.shape[1]),  # actual decoded frames, not the header claim
        path=path,
        record_id=record_id,
    )


def load_audio(audio_path: str | Path, data_root: str | Path = ".", record_id: str = "") -> AudioData:
    resolved, resolution = locate_audio(audio_path, data_root, record_id)
    audio = load_wav(resolved, record_id)
    audio.source_audio_path = str(audio_path)
    audio.path_resolution = resolution
    return audio


def save_wav_pcm16(path: str | Path, signal: np.ndarray, sample_rate: int) -> Path:
    """Write a mono float signal in ``[-1, 1]`` as 16-bit PCM WAV."""
    path = Path(path)
    if signal.ndim != 1:
        raise ValueError(f"save_wav_pcm16 expects a mono 1-D signal, got shape {signal.shape}")
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.round(np.clip(signal, -1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(int(sample_rate))
        wav.writeframes(pcm.tobytes())
    return path


def read_manifest(path: str | Path) -> list[dict[str, str]]:
    path = Path(path)
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames:
            raise ValueError(f"manifest has no header: {path}")
        missing = [name for name in MANIFEST_REQUIRED_COLUMNS if name not in reader.fieldnames]
        if missing:
            raise ValueError(f"manifest {path} is missing columns: {', '.join(missing)}")
        rows = [dict(row) for row in reader]
    seen: set[str] = set()
    for line_number, row in enumerate(rows, start=2):
        record_id = row["record_id"].strip()
        if not record_id or not row["audio_path"].strip():
            raise ValueError(f"manifest {path} line {line_number}: empty record_id or audio_path")
        if record_id in seen:
            raise ValueError(f"manifest {path} line {line_number}: duplicate record_id {record_id}")
        seen.add(record_id)
    return rows


def iter_manifest_audio(
    rows: list[dict[str, str]], data_root: str | Path = "."
) -> Iterator[tuple[dict[str, str], AudioData | None, AudioLoadError | None]]:
    for row in rows:
        record_id = row["record_id"]
        try:
            audio = load_audio(row["audio_path"], data_root, record_id)
        except AudioLoadError as error:
            yield row, None, error
            continue
        audio.metadata = row
        yield row, audio, None
