"""Amplitude normalization, optional silence trimming, and audio quality checks.

Normalization policy (default ``AudioNormalizationConfig()``)
------------------------------------------------------------
1. **DC removal**: subtract the signal mean. Some recording devices add a
   constant offset that wastes headroom and biases energy measurements.
2. **Peak normalization to -1 dBFS**: scale so the largest absolute sample is
   ``10 ** (-1 / 20) ~= 0.891``. This evens out level differences between
   speakers/devices (K04 and K08 were recorded separately) while leaving
   1 dB of headroom so the 16-bit WAV written afterwards never clips.
   ``"rms"`` normalization to a target loudness is available as an option;
   its gain is capped so the peak still stays at or below ``target_peak_dbfs``.
3. **Gain cap**: gain is limited to ``max_gain_db`` (30 dB) so near-silent or
   empty recordings are not amplified into loud noise. Such files are reported.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np


NORMALIZATION_METHODS = ("peak", "rms", "none")


@dataclass(frozen=True)
class AudioNormalizationConfig:
    remove_dc: bool = True
    method: str = "peak"
    target_peak_dbfs: float = -1.0
    target_rms_dbfs: float = -23.0
    max_gain_db: float = 30.0

    trim_silence: bool = False
    trim_padding_seconds: float = 0.10

    # Silence detection (frame RMS relative to the loudest frame).
    frame_seconds: float = 0.025
    hop_seconds: float = 0.010
    silence_top_db: float = 40.0

    # Quality thresholds used to raise issues.
    clip_threshold: float = 0.999
    clip_fraction_warning: float = 0.001
    near_silent_peak_dbfs: float = -40.0
    min_duration_seconds: float = 0.5
    max_edge_silence_seconds: float = 2.0
    dc_offset_warning: float = 0.01

    def __post_init__(self) -> None:
        if self.method not in NORMALIZATION_METHODS:
            raise ValueError(f"unknown normalization method '{self.method}', expected one of {NORMALIZATION_METHODS}")
        if self.target_peak_dbfs > 0:
            raise ValueError("target_peak_dbfs must be <= 0 dBFS")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def db_to_amplitude(db: float) -> float:
    return float(10.0 ** (db / 20.0))


def amplitude_to_db(value: float) -> float:
    return float(20.0 * np.log10(value)) if value > 0 else float("-inf")


def _frame_rms_db(signal: np.ndarray, sample_rate: int, config: AudioNormalizationConfig) -> tuple[np.ndarray, int, int]:
    frame = max(1, int(round(config.frame_seconds * sample_rate)))
    hop = max(1, int(round(config.hop_seconds * sample_rate)))
    if len(signal) <= frame:
        rms = np.array([np.sqrt(np.mean(np.square(signal, dtype=np.float64)))]) if len(signal) else np.zeros(1)
    else:
        count = 1 + (len(signal) - frame) // hop
        frames = np.lib.stride_tricks.sliding_window_view(signal, frame)[::hop][:count]
        rms = np.sqrt(np.mean(np.square(frames, dtype=np.float64), axis=1))
    with np.errstate(divide="ignore"):
        return 20.0 * np.log10(rms), frame, hop


def find_speech_bounds(signal: np.ndarray, sample_rate: int, config: AudioNormalizationConfig) -> tuple[int, int] | None:
    frame_db, frame, hop = _frame_rms_db(signal, sample_rate, config)
    loudest = float(np.max(frame_db))
    if not np.isfinite(loudest):
        return None
    active = np.flatnonzero(frame_db >= loudest - config.silence_top_db)
    start = int(active[0] * hop)
    end = int(min(len(signal), active[-1] * hop + frame))
    return start, end


def analyze_signal(signal: np.ndarray, sample_rate: int, config: AudioNormalizationConfig = AudioNormalizationConfig()) -> dict[str, Any]:
    signal = np.asarray(signal, dtype=np.float32)
    n = len(signal)
    duration = n / sample_rate if sample_rate else 0.0
    peak = float(np.max(np.abs(signal))) if n else 0.0
    rms = float(np.sqrt(np.mean(np.square(signal, dtype=np.float64)))) if n else 0.0
    clipped = int(np.count_nonzero(np.abs(signal) >= config.clip_threshold)) if n else 0
    bounds = find_speech_bounds(signal, sample_rate, config) if n else None
    leading = bounds[0] / sample_rate if bounds else duration
    trailing = (n - bounds[1]) / sample_rate if bounds else duration

    stats = {
        "num_samples": n,
        "duration_seconds": round(duration, 6),
        "peak": round(peak, 6),
        "peak_dbfs": round(amplitude_to_db(peak), 3),
        "rms_dbfs": round(amplitude_to_db(rms), 3),
        "dc_offset": round(float(np.mean(signal, dtype=np.float64)) if n else 0.0, 6),
        "clipped_samples": clipped,
        "clipped_fraction": round(clipped / n, 6) if n else 0.0,
        "leading_silence_seconds": round(leading, 3),
        "trailing_silence_seconds": round(trailing, 3),
    }

    issues = []
    if duration < config.min_duration_seconds:
        issues.append("too_short")
    if peak == 0.0 or amplitude_to_db(peak) < config.near_silent_peak_dbfs:
        issues.append("near_silent")
    if n and clipped / n >= config.clip_fraction_warning:
        issues.append("clipping")
    if abs(stats["dc_offset"]) >= config.dc_offset_warning:
        issues.append("dc_offset")
    if bounds and leading > config.max_edge_silence_seconds:
        issues.append("long_leading_silence")
    if bounds and trailing > config.max_edge_silence_seconds:
        issues.append("long_trailing_silence")
    stats["issues"] = issues
    return stats


def remove_dc_offset(signal: np.ndarray) -> np.ndarray:
    if not len(signal):
        return signal
    return (signal - np.mean(signal, dtype=np.float64)).astype(np.float32)


def trim_edge_silence(signal: np.ndarray, sample_rate: int, config: AudioNormalizationConfig) -> tuple[np.ndarray, int, int]:
    bounds = find_speech_bounds(signal, sample_rate, config)
    if bounds is None:
        return signal, 0, len(signal)
    pad = int(round(config.trim_padding_seconds * sample_rate))
    start, end = max(0, bounds[0] - pad), min(len(signal), bounds[1] + pad)
    return signal[start:end], start, end


def compute_gain(signal: np.ndarray, config: AudioNormalizationConfig) -> tuple[float, bool]:
    if config.method == "none" or not len(signal):
        return 1.0, False
    peak = float(np.max(np.abs(signal)))
    if peak == 0.0:
        return 1.0, False
    peak_gain = db_to_amplitude(config.target_peak_dbfs) / peak
    if config.method == "peak":
        gain = peak_gain
    else:  # rms, never allowed to push the peak above target_peak_dbfs
        rms = float(np.sqrt(np.mean(np.square(signal, dtype=np.float64))))
        gain = min(db_to_amplitude(config.target_rms_dbfs) / rms, peak_gain)
    max_gain = db_to_amplitude(config.max_gain_db)
    if gain > max_gain:
        return max_gain, True
    return gain, False


def normalize_signal(
    signal: np.ndarray, sample_rate: int, config: AudioNormalizationConfig = AudioNormalizationConfig()
) -> tuple[np.ndarray, dict[str, Any]]:
    """Apply DC removal, optional edge trimming, and gain. Returns ``(signal, info)``."""
    out = np.asarray(signal, dtype=np.float32)
    info: dict[str, Any] = {"trim_start_sample": 0, "trim_end_sample": len(out)}
    if config.remove_dc:
        out = remove_dc_offset(out)
    if config.trim_silence:
        out, start, end = trim_edge_silence(out, sample_rate, config)
        info.update(trim_start_sample=start, trim_end_sample=end)
    gain, limited = compute_gain(out, config)
    if gain != 1.0:
        out = (out * gain).astype(np.float32)
    # Safety net: never hand values outside [-1, 1] to a PCM writer.
    out = np.clip(out, -1.0, 1.0)
    info.update(gain_db=round(amplitude_to_db(gain), 3), gain_limited=limited)
    return out, info
