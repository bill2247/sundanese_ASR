from __future__ import annotations

from math import gcd

import numpy as np
from scipy.signal import resample_poly


TARGET_SAMPLE_RATE = 16_000
CHANNEL_POLICIES = ("mean", "first")


def to_mono(waveform: np.ndarray, policy: str = "mean") -> np.ndarray:
    """Return a 1-D float32 mono signal from ``(channels, samples)`` or 1-D input."""
    if policy not in CHANNEL_POLICIES:
        raise ValueError(f"unknown channel policy '{policy}', expected one of {CHANNEL_POLICIES}")
    if waveform.ndim == 1:
        return waveform.astype(np.float32, copy=False)
    if waveform.ndim != 2:
        raise ValueError(f"expected (channels, samples) waveform, got shape {waveform.shape}")
    if waveform.shape[0] == 1:
        return waveform[0].astype(np.float32, copy=False)
    if policy == "first":
        return waveform[0].astype(np.float32, copy=True)
    return waveform.mean(axis=0, dtype=np.float64).astype(np.float32)


def resample(signal: np.ndarray, orig_sample_rate: int, target_sample_rate: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Resample a 1-D signal; a no-op when the rates already match."""
    if signal.ndim != 1:
        raise ValueError(f"resample expects a mono 1-D signal, got shape {signal.shape}")
    if orig_sample_rate <= 0 or target_sample_rate <= 0:
        raise ValueError(f"sample rates must be positive, got {orig_sample_rate} -> {target_sample_rate}")
    if orig_sample_rate == target_sample_rate:
        return signal
    divisor = gcd(orig_sample_rate, target_sample_rate)
    up, down = target_sample_rate // divisor, orig_sample_rate // divisor
    # float64 for the filter, then back to float32 for storage/models.
    return resample_poly(signal.astype(np.float64), up, down).astype(np.float32)


def to_mono_16k(
    waveform: np.ndarray,
    sample_rate: int,
    target_sample_rate: int = TARGET_SAMPLE_RATE,
    channel_policy: str = "mean",
) -> tuple[np.ndarray, int]:
    """Convenience wrapper: downmix, then resample. Returns ``(signal, rate)``."""
    mono = to_mono(waveform, channel_policy)
    return resample(mono, sample_rate, target_sample_rate), target_sample_rate
