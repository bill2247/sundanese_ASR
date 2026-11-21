"""Create reproducible speaker-independent corpus splits.

Run from the repository root:

    python -m src.data.split_dataset

Speakers are atomic split units. Exact duplicate WAV files are joined into one
leakage group before assignment. Speaker pitch and utterance duration
distributions are used when balancing the split groups.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import random
import wave
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np


SPLITS = ("train", "validation", "test")
DEFAULT_RATIOS = {"train": 0.70, "validation": 0.15, "test": 0.15}
PITCH_SAMPLE_RATE = 8000
PITCH_MIN_HZ = 60.0
PITCH_MAX_HZ = 400.0
PITCH_FRAME_SECONDS = 0.040
PITCH_SAMPLE_POSITIONS = (0.25, 0.50, 0.75)
PITCH_BOUNDS = (60.0, 100.0, 125.0, 150.0, 180.0, 220.0, 280.0, 400.0)

FEATURE_COLUMNS = (
    "audio_duration_seconds",
    "audio_sha256",
    "estimated_pitch_median_hz",
    "pitch_sampled_frames",
    "pitch_voiced_frames",
    "pitch_voiced_fraction",
    "leakage_group_id",
    "split",
)


def read_manifest(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames:
            raise ValueError(f"Manifest has no header: {path}")
        rows = [dict(row) for row in reader]
    required = {"record_id", "source_id", "speaker_id", "audio_path", "duration_seconds"}
    missing = sorted(required - set(reader.fieldnames))
    if missing:
        raise ValueError(f"Manifest is missing required columns: {', '.join(missing)}")
    for row_number, row in enumerate(rows, start=2):
        missing_values = [name for name in ("record_id", "source_id", "speaker_id", "audio_path") if not row.get(name, "").strip()]
        if missing_values:
            raise ValueError(f"Manifest row {row_number} has empty required fields: {', '.join(missing_values)}")
    counts = Counter(row["record_id"] for row in rows)
    duplicate_ids = [record_id for record_id, count in counts.items() if count > 1]
    if duplicate_ids:
        raise ValueError(f"Duplicate record_id values in input manifest: {duplicate_ids[:10]}")
    return rows


def _decode_pcm(raw: bytes, sample_width: int) -> np.ndarray:
    if sample_width == 1:
        return (np.frombuffer(raw, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
    if sample_width == 2:
        return np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if sample_width == 3:
        packed = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        values = packed[:, 0].astype(np.int32) | (packed[:, 1].astype(np.int32) << 8) | (packed[:, 2].astype(np.int32) << 16)
        values = (values ^ 0x800000) - 0x800000
        return values.astype(np.float32) / 8388608.0
    if sample_width == 4:
        return np.frombuffer(raw, dtype="<i4").astype(np.float32) / 2147483648.0
    raise ValueError(f"Unsupported PCM sample width: {sample_width} bytes")


def _to_pitch_rate(signal: np.ndarray, sample_rate: int) -> np.ndarray:
    if sample_rate == PITCH_SAMPLE_RATE:
        return signal
    if sample_rate > PITCH_SAMPLE_RATE and sample_rate % PITCH_SAMPLE_RATE == 0:
        factor = sample_rate // PITCH_SAMPLE_RATE
        usable = len(signal) - (len(signal) % factor)
        if usable:
            # Block averaging is a simple low-pass before integer decimation.
            return signal[:usable].reshape(-1, factor).mean(axis=1)
    source_times = np.arange(len(signal), dtype=np.float64) / sample_rate
    target_count = int(round(len(signal) * PITCH_SAMPLE_RATE / sample_rate))
    target_times = np.arange(target_count, dtype=np.float64) / PITCH_SAMPLE_RATE
    return np.interp(target_times, source_times, signal).astype(np.float32)


def estimate_pitch(signal: np.ndarray, sample_rate: int = PITCH_SAMPLE_RATE) -> tuple[float | None, int, int]:
    """Estimate median F0 from three evenly spaced 40 ms autocorrelation frames."""
    frame_size = max(1, int(sample_rate * PITCH_FRAME_SECONDS))
    hop = max(1, frame_size // 2)
    if len(signal) < frame_size:
        return None, 0, 0
    window = np.hanning(frame_size).astype(np.float32)
    minimum_lag = max(2, int(sample_rate / PITCH_MAX_HZ))
    maximum_lag = min(frame_size - 2, int(sample_rate / PITCH_MIN_HZ))
    pitches = []
    frame_count = 0
    for position in PITCH_SAMPLE_POSITIONS:
        center = int(position * (len(signal) - frame_size))
        start = max(0, min(center, len(signal) - frame_size))
        frame = signal[start:start + frame_size].astype(np.float32, copy=True)
        frame -= frame.mean()
        frame *= window
        energy = float(np.dot(frame, frame))
        frame_count += 1
        if energy < 1e-7:
            continue
        autocorrelation = np.correlate(frame, frame, mode="full")[frame_size - 1:]
        search = autocorrelation[minimum_lag:maximum_lag + 1]
        if not len(search):
            continue
        lag = int(np.argmax(search)) + minimum_lag
        confidence = float(autocorrelation[lag] / autocorrelation[0])
        if confidence < 0.30:
            continue
        fractional_lag = float(lag)
        if minimum_lag < lag < maximum_lag:
            left, peak, right = (float(autocorrelation[lag - 1]), float(autocorrelation[lag]), float(autocorrelation[lag + 1]))
            denominator = left - 2.0 * peak + right
            if abs(denominator) > 1e-12:
                fractional_lag += 0.5 * (left - right) / denominator
        pitch = sample_rate / fractional_lag
        if PITCH_MIN_HZ <= pitch <= PITCH_MAX_HZ:
            pitches.append(pitch)
    return (float(np.median(pitches)) if pitches else None, frame_count, len(pitches))


def audio_features(path: Path, fallback_duration: str) -> dict[str, Any]:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    sha256 = digest.hexdigest()
    try:
        with wave.open(str(path), "rb") as wav:
            sample_rate = wav.getframerate()
            channels = wav.getnchannels()
            sample_width = wav.getsampwidth()
            frame_count = wav.getnframes()
            raw = wav.readframes(frame_count)
        duration = frame_count / sample_rate if sample_rate else None
        signal = _decode_pcm(raw, sample_width)
        if channels > 1:
            usable = len(signal) - (len(signal) % channels)
            signal = signal[:usable].reshape(-1, channels).mean(axis=1)
        signal = _to_pitch_rate(signal, sample_rate)
        pitch, sampled, voiced = estimate_pitch(signal)
        return {
            "duration": duration,
            "pitch": pitch,
            "pitch_sampled_frames": sampled,
            "pitch_voiced_frames": voiced,
            "pitch_voiced_fraction": voiced / sampled if sampled else 0.0,
            "sha256": sha256,
            "error": "",
        }
    except (OSError, EOFError, wave.Error, ValueError) as error:
        try:
            duration_fallback = float(fallback_duration)
        except (TypeError, ValueError):
            duration_fallback = None
        return {
            "duration": duration_fallback,
            "pitch": None,
            "pitch_sampled_frames": 0,
            "pitch_voiced_frames": 0,
            "pitch_voiced_fraction": 0.0,
            "sha256": sha256,
            "error": f"{type(error).__name__}: {error}",
        }


def quantile_edges(values: list[float], count: int = 5) -> list[float]:
    if not values:
        return []
    edges = [float(np.quantile(values, index / count)) for index in range(1, count)]
    return sorted(set(edges))


def bucket_index(value: float, edges: list[float]) -> int:
    return int(np.searchsorted(np.asarray(edges, dtype=np.float64), value, side="right"))


class UnionFind:
    def __init__(self, items: list[str]):
        self.parent = {item: item for item in items}

    def find(self, item: str) -> str:
        while self.parent[item] != item:
            self.parent[item] = self.parent[self.parent[item]]
            item = self.parent[item]
        return item

    def union(self, left: str, right: str) -> None:
        root_left, root_right = self.find(left), self.find(right)
        if root_left != root_right:
            smaller, larger = sorted((root_left, root_right))
            self.parent[larger] = smaller


def _speaker_pitch_rows(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[row["speaker_id"]].append(row)
    return grouped


def build_leakage_groups(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    speakers = sorted({row["speaker_id"] for row in rows})
    union_find = UnionFind(speakers)
    by_hash: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        if row["_audio_sha256"]:
            by_hash[row["_audio_sha256"]].add(row["speaker_id"])
    duplicate_groups = []
    for digest, members in sorted(by_hash.items()):
        matching_rows = [row for row in rows if row["_audio_sha256"] == digest]
        if len(matching_rows) > 1:
            for speaker in sorted(members)[1:]:
                union_find.union(sorted(members)[0], speaker)
            duplicate_groups.append({
                "sha256": digest,
                "speaker_ids": sorted(members),
                "record_ids": sorted(row["record_id"] for row in matching_rows),
            })
    components: dict[str, list[str]] = defaultdict(list)
    for speaker in speakers:
        components[union_find.find(speaker)].append(speaker)
    groups = [
        {"group_id": members[0] if len(members) == 1 else "DUP:" + "+".join(members), "speaker_ids": sorted(members)}
        for _, members in sorted(components.items())
    ]
    return groups, duplicate_groups


def _histogram_bin_labels(edges: list[float], prefix: str) -> list[str]:
    values = [float("-inf"), *edges, float("inf")]
    return [f"{prefix}{index}" for index in range(len(values) - 1)]


def _build_vectors_and_names(
    rows: list[dict[str, Any]],
    groups: list[dict[str, Any]],
    source_ids: list[str],
    duration_edges: list[float],
) -> tuple[list[np.ndarray], list[str], list[str]]:
    pitch_bins = ["unvoiced", "60-100", "100-125", "125-150", "150-180", "180-220", "220-280", "280-400"]
    duration_bins = _histogram_bin_labels(duration_edges, "duration_bin_")
    dimensions = ["records", "duration_seconds", "speakers"]
    dimensions += [f"records:{source}" for source in source_ids]
    dimensions += [f"speakers:{source}" for source in source_ids]
    dimensions += [f"pitch:{label}" for label in pitch_bins]
    dimensions += [f"duration:{label}" for label in duration_bins]
    positions = {name: index for index, name in enumerate(dimensions)}
    records_by_speaker = _speaker_pitch_rows(rows)
    group_vectors = []
    for group in groups:
        vector = np.zeros(len(dimensions), dtype=np.float64)
        vector[positions["speakers"]] = len(group["speaker_ids"])
        for speaker_id in group["speaker_ids"]:
            speaker_rows = records_by_speaker[speaker_id]
            source_id = speaker_rows[0]["source_id"]
            vector[positions[f"speakers:{source_id}"]] += 1
            for row in speaker_rows:
                duration = row["_duration_seconds"] or 0.0
                vector[positions["records"]] += 1
                vector[positions["duration_seconds"]] += duration
                vector[positions[f"records:{source_id}"]] += 1
                pitch = row["_pitch_median_hz"]
                pitch_label = "unvoiced" if pitch is None else pitch_bins[bucket_index(pitch, list(PITCH_BOUNDS[1:-1])) + 1]
                vector[positions[f"pitch:{pitch_label}"]] += 1
                duration_label = duration_bins[bucket_index(duration, duration_edges)]
                vector[positions[f"duration:{duration_label}"]] += 1
        group_vectors.append(vector)
    return group_vectors, dimensions, pitch_bins


def assignment_score(
    assignment: list[int],
    groups: list[dict[str, Any]],
    vectors: list[np.ndarray],
    dimension_names: list[str],
    ratios: dict[str, float],
    require_source_coverage: bool,
) -> float:
    names = {name: index for index, name in enumerate(dimension_names)}
    totals = np.sum(vectors, axis=0)
    buckets = np.zeros((len(SPLITS), len(dimension_names)), dtype=np.float64)
    for group_index, split_index in enumerate(assignment):
        if split_index < 0:
            continue
        buckets[split_index] += vectors[group_index]
    if require_source_coverage:
        for split_index in range(len(SPLITS)):
            for name in dimension_names:
                if name.startswith("speakers:") and buckets[split_index, names[name]] < 1:
                    return float("inf")
    weights = np.ones(len(dimension_names), dtype=np.float64)
    weights[names["records"]] = 6.0
    weights[names["duration_seconds"]] = 2.0
    weights[names["speakers"]] = 1.5
    for index, name in enumerate(dimension_names):
        if name.startswith("records:"):
            weights[index] = 3.0
        elif name.startswith("speakers:"):
            weights[index] = 2.0
        elif name.startswith("pitch:") or name.startswith("duration:"):
            weights[index] = 1.5
    score = 0.0
    for split_index, split_name in enumerate(SPLITS):
        target = totals * ratios[split_name]
        denominator = np.maximum(target, 1.0)
        deviations = (buckets[split_index] - target) / denominator
        score += float(np.sum(weights * deviations * deviations))
    return score


def make_initial_assignment(
    groups: list[dict[str, Any]],
    vectors: list[np.ndarray],
    dimension_names: list[str],
    ratios: dict[str, float],
    source_ids: list[str],
    rng: random.Random,
) -> list[int]:
    assignment: list[int | None] = [None] * len(groups)
    unit_sources = [
        {source for source in source_ids if any(speaker.startswith(source + ":") for speaker in group["speaker_ids"])}
        for group in groups
    ]
    # Seed every source into each split before filling the remaining groups.
    for source_id in source_ids:
        for split_index in range(len(SPLITS)):
            covered = any(
                assignment[index] == split_index and source_id in unit_sources[index]
                for index in range(len(groups))
            )
            if covered:
                continue
            candidates = [index for index, sources in enumerate(unit_sources) if source_id in sources and assignment[index] is None]
            if candidates:
                assignment[rng.choice(candidates)] = split_index
    assigned = [value if value is not None else -1 for value in assignment]
    for index, sources in enumerate(unit_sources):
        if not sources:
            raise ValueError(f"Speaker group has no recognized source ID: {groups[index]}")
    # Fill remaining units greedily by the lowest intermediate balance cost.
    remaining = [index for index, split_index in enumerate(assignment) if split_index is None]
    rng.shuffle(remaining)
    record_dim = dimension_names.index("records")
    remaining.sort(key=lambda index: vectors[index][record_dim], reverse=True)
    for group_index in remaining:
        candidates = []
        for split_index in range(len(SPLITS)):
            trial = assigned.copy()
            trial[group_index] = split_index
            score = assignment_score(trial, groups, vectors, dimension_names, ratios, False)
            candidates.append((score, rng.random(), split_index))
        chosen = min(candidates)[2]
        assigned[group_index] = chosen
    if any(split_index < 0 for split_index in assigned):
        raise RuntimeError("Internal error: a speaker group was not assigned")
    return assigned


def optimize_assignment(
    groups: list[dict[str, Any]],
    vectors: list[np.ndarray],
    dimension_names: list[str],
    ratios: dict[str, float],
    source_ids: list[str],
    seed: int,
    restarts: int = 20,
    iterations: int = 3000,
) -> tuple[list[int], float]:
    rng = random.Random(seed)
    best_assignment = None
    best_score = float("inf")
    for _ in range(restarts):
        assignment = make_initial_assignment(groups, vectors, dimension_names, ratios, source_ids, rng)
        score = assignment_score(assignment, groups, vectors, dimension_names, ratios, True)
        for _ in range(iterations):
            group_index = rng.randrange(len(groups))
            old_split = assignment[group_index]
            new_split = rng.choice([index for index in range(len(SPLITS)) if index != old_split])
            assignment[group_index] = new_split
            candidate_score = assignment_score(assignment, groups, vectors, dimension_names, ratios, True)
            if candidate_score < score - 1e-12:
                score = candidate_score
            else:
                assignment[group_index] = old_split
        if score < best_score:
            best_assignment = assignment.copy()
            best_score = score
    if best_assignment is None or not np.isfinite(best_score):
        raise ValueError("Cannot create splits with every source represented in train, validation, and test")
    return best_assignment, best_score


def percentiles(values: list[float]) -> dict[str, float | None]:
    if not values:
        return {"p10": None, "p25": None, "p50": None, "p75": None, "p90": None}
    return {f"p{p}": float(np.percentile(values, p)) for p in (10, 25, 50, 75, 90)}


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def split_dataset(
    repository_root: Path,
    manifest_path: Path,
    output_dir: Path,
    ratios: dict[str, float],
    seed: int,
) -> dict[str, Any]:
    if set(ratios) != set(SPLITS) or any(value <= 0 for value in ratios.values()) or not np.isclose(sum(ratios.values()), 1.0):
        raise ValueError("Split ratios must be positive and sum to 1.0")
    rows = read_manifest(manifest_path)
    source_ids = sorted({row["source_id"] for row in rows})
    feature_errors = []
    rows_by_speaker: dict[str, list[dict[str, Any]]] = defaultdict(list)
    rows_by_sha: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row_number, row in enumerate(rows, start=2):
        audio_path = repository_root / row["audio_path"]
        if not audio_path.is_file():
            raise FileNotFoundError(f"Audio path missing for {row['record_id']}: {audio_path}")
        features = audio_features(audio_path, row.get("duration_seconds", ""))
        row["_duration_seconds"] = float(features["duration"] or 0.0)
        row["_pitch_median_hz"] = features["pitch"]
        row["_pitch_sampled_frames"] = features["pitch_sampled_frames"]
        row["_pitch_voiced_frames"] = features["pitch_voiced_frames"]
        row["_pitch_voiced_fraction"] = features["pitch_voiced_fraction"]
        row["_audio_sha256"] = features["sha256"]
        if features["error"]:
            feature_errors.append({"record_id": row["record_id"], "error": features["error"]})
        rows_by_speaker[row["speaker_id"]].append(row)
        if features["sha256"]:
            rows_by_sha[features["sha256"]].append(row)

    groups, duplicate_audio_groups = build_leakage_groups(rows)
    for group_index, group in enumerate(groups):
        group["_index"] = group_index
        group["_source_ids"] = sorted({
            next(row["source_id"] for row in rows_by_speaker[speaker]) for speaker in group["speaker_ids"]
        })
        group["_leakage_group_id"] = f"LG{group_index + 1:03d}"
    duration_values = [row["_duration_seconds"] for row in rows if row["_duration_seconds"] > 0]
    duration_edges = quantile_edges(duration_values)
    vectors, dimension_names, pitch_bins = _build_vectors_and_names(rows, groups, source_ids, duration_edges)
    assignment, assignment_cost = optimize_assignment(groups, vectors, dimension_names, ratios, source_ids, seed)
    group_split = {group["_index"]: SPLITS[assignment[group["_index"]]] for group in groups}
    speaker_split = {}
    speaker_group = {}
    for group in groups:
        split_name = group_split[group["_index"]]
        for speaker_id in group["speaker_ids"]:
            speaker_split[speaker_id] = split_name
            speaker_group[speaker_id] = group["_leakage_group_id"]

    for row in rows:
        row["split"] = speaker_split[row["speaker_id"]]
        row["leakage_group_id"] = speaker_group[row["speaker_id"]]
        row["audio_duration_seconds"] = f"{row['_duration_seconds']:.6f}"
        row["audio_sha256"] = row["_audio_sha256"]
        row["estimated_pitch_median_hz"] = "" if row["_pitch_median_hz"] is None else f"{row['_pitch_median_hz']:.3f}"
        row["pitch_sampled_frames"] = str(row["_pitch_sampled_frames"])
        row["pitch_voiced_frames"] = str(row["_pitch_voiced_frames"])
        row["pitch_voiced_fraction"] = f"{row['_pitch_voiced_fraction']:.4f}"

    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_columns = list(rows[0].keys()) if rows else []
    private_columns = [name for name in manifest_columns if name.startswith("_")]
    manifest_columns = [name for name in manifest_columns if name not in private_columns]
    final_columns = manifest_columns + [column for column in FEATURE_COLUMNS if column not in manifest_columns]
    for split_name in SPLITS:
        selected = [row for row in rows if row["split"] == split_name]
        write_csv(output_dir / f"{split_name}.csv", final_columns, selected)
    write_csv(output_dir / "manifest.csv", final_columns, rows)

    speaker_feature_rows = []
    for speaker_id, speaker_rows in sorted(rows_by_speaker.items()):
        durations = [row["_duration_seconds"] for row in speaker_rows if row["_duration_seconds"] > 0]
        pitches = [row["_pitch_median_hz"] for row in speaker_rows if row["_pitch_median_hz"] is not None]
        speaker_feature_rows.append({
            "speaker_id": speaker_id,
            "source_id": speaker_rows[0]["source_id"],
            "split": speaker_split[speaker_id],
            "leakage_group_id": speaker_group[speaker_id],
            "record_count": len(speaker_rows),
            "duration_total_seconds": f"{sum(durations):.3f}",
            "duration_p50_seconds": f"{np.median(durations):.3f}" if durations else "",
            "duration_p90_seconds": f"{np.percentile(durations, 90):.3f}" if durations else "",
            "pitch_record_coverage": f"{len(pitches) / len(speaker_rows):.4f}",
            "pitch_p10_hz": f"{np.percentile(pitches, 10):.3f}" if pitches else "",
            "pitch_p50_hz": f"{np.median(pitches):.3f}" if pitches else "",
            "pitch_p90_hz": f"{np.percentile(pitches, 90):.3f}" if pitches else "",
        })
    write_csv(output_dir / "speaker_features.csv", list(speaker_feature_rows[0]) if speaker_feature_rows else [], speaker_feature_rows)

    split_report: dict[str, Any] = {
        "schema_version": 1,
        "input_manifest": manifest_path.relative_to(repository_root).as_posix() if manifest_path.is_relative_to(repository_root) else manifest_path.as_posix(),
        "config": {
            "seed": seed,
            "ratios": ratios,
            "python_version": platform.python_version(),
            "numpy_version": np.__version__,
            "input_manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
            "speaker_independent": True,
            "exact_audio_hash": "SHA-256 of complete WAV file bytes",
            "pitch_estimator": "three evenly spaced 40 ms autocorrelation frames per utterance after integer-ratio downsampling to 8 kHz",
            "pitch_range_hz": [PITCH_MIN_HZ, PITCH_MAX_HZ],
            "pitch_voicing_threshold": 0.30,
            "duration_source": "WAV frame count / sample rate",
            "balancing_features": ["record count", "source representation", "audio duration", "pitch histogram", "duration quantile histogram"],
            "assignment_optimizer": {"random_restarts": 20, "local_move_iterations": 3000, "objective_cost": round(assignment_cost, 8)},
        },
        "summary": {},
        "source_split_summary": {},
        "speaker_assignments": {speaker: {"split": speaker_split[speaker], "leakage_group_id": speaker_group[speaker]} for speaker in sorted(speaker_split)},
        "speaker_overlap_checks": {},
        "duplicate_audio_groups": duplicate_audio_groups,
        "feature_errors": feature_errors,
        "pitch_distribution_method_note": "Pitch is an approximate F0 estimate used to balance splits, not a phonetic measurement. Missing/voiceless estimates are counted separately.",
    }

    split_pitch_edges = list(PITCH_BOUNDS[1:-1])
    pitch_labels = ["unvoiced", "60-100", "100-125", "125-150", "150-180", "180-220", "220-280", "280-400"]
    duration_labels = _histogram_bin_labels(duration_edges, "duration_bin_")
    overall_duration = [row["_duration_seconds"] for row in rows if row["_duration_seconds"] > 0]
    overall_pitch = [row["_pitch_median_hz"] for row in rows if row["_pitch_median_hz"] is not None]
    source_counts = Counter(row["source_id"] for row in rows)
    pitch_hist_total = Counter(
        "unvoiced" if row["_pitch_median_hz"] is None else pitch_labels[bucket_index(row["_pitch_median_hz"], split_pitch_edges) + 1]
        for row in rows
    )
    duration_hist_total = Counter(duration_labels[bucket_index(row["_duration_seconds"] or 0.0, duration_edges)] for row in rows)

    for split_name in SPLITS:
        selected = [row for row in rows if row["split"] == split_name]
        durations = [row["_duration_seconds"] for row in selected if row["_duration_seconds"] > 0]
        pitches = [row["_pitch_median_hz"] for row in selected if row["_pitch_median_hz"] is not None]
        split_speakers = sorted({row["speaker_id"] for row in selected})
        split_pitch_hist = Counter(
            "unvoiced" if row["_pitch_median_hz"] is None else pitch_labels[bucket_index(row["_pitch_median_hz"], split_pitch_edges) + 1]
            for row in selected
        )
        split_duration_hist = Counter(duration_labels[bucket_index(row["_duration_seconds"] or 0.0, duration_edges)] for row in selected)
        source_summary = {}
        for source_id in source_ids:
            source_rows = [row for row in selected if row["source_id"] == source_id]
            source_summary[source_id] = {
                "records": len(source_rows),
                "speakers": len({row["speaker_id"] for row in source_rows}),
                "target_record_count_by_ratio": round(source_counts[source_id] * ratios[split_name], 3),
                "duration_seconds": round(sum(row["_duration_seconds"] or 0.0 for row in source_rows), 3),
            }
        split_report["source_split_summary"][split_name] = source_summary
        split_report["summary"][split_name] = {
            "records": len(selected),
            "target_records_by_ratio": round(len(rows) * ratios[split_name], 3),
            "speakers": len(split_speakers),
            "speaker_ids": split_speakers,
            "duration_seconds": round(sum(durations), 3),
            "duration_percentiles_seconds": percentiles(durations),
            "pitch_estimates": len(pitches),
            "pitch_coverage": round(len(pitches) / len(selected), 4) if selected else 0.0,
            "pitch_percentiles_hz": percentiles(pitches),
            "pitch_histogram": {label: split_pitch_hist[label] for label in pitch_labels},
            "duration_histogram": {label: split_duration_hist[label] for label in duration_labels},
        }
    split_sets = {name: {row["speaker_id"] for row in rows if row["split"] == name} for name in SPLITS}
    audio_hash_sets = {
        name: {row["_audio_sha256"] for row in rows if row["split"] == name and row["_audio_sha256"]}
        for name in SPLITS
    }
    for left, right in (("train", "validation"), ("train", "test"), ("validation", "test")):
        split_report["speaker_overlap_checks"][f"{left}__{right}"] = sorted(split_sets[left] & split_sets[right])
    split_report["audio_hash_overlap_checks"] = {}
    for left, right in (("train", "validation"), ("train", "test"), ("validation", "test")):
        split_report["audio_hash_overlap_checks"][f"{left}__{right}"] = sorted(audio_hash_sets[left] & audio_hash_sets[right])
    split_report["summary"]["overall"] = {
        "records": len(rows),
        "speakers": len(rows_by_speaker),
        "sources": {source: source_counts[source] for source in source_ids},
        "duration_seconds": round(sum(overall_duration), 3),
        "duration_percentiles_seconds": percentiles(overall_duration),
        "pitch_estimates": len(overall_pitch),
        "pitch_coverage": round(len(overall_pitch) / len(rows), 4) if rows else 0.0,
        "pitch_percentiles_hz": percentiles(overall_pitch),
        "pitch_histogram": dict(sorted(pitch_hist_total.items())),
        "duration_histogram": dict(sorted(duration_hist_total.items())),
        "duplicate_audio_groups": len(duplicate_audio_groups),
        "feature_errors": len(feature_errors),
    }
    report_path = output_dir / "split_report.json"
    report_path.write_text(json.dumps(split_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return split_report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--input", type=Path, default=Path("data/processed/canonical_manifest.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/splits"))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--train-ratio", type=float, default=0.70)
    parser.add_argument("--validation-ratio", type=float, default=0.15)
    parser.add_argument("--test-ratio", type=float, default=0.15)
    args = parser.parse_args()
    repository_root = args.repository_root.resolve()
    input_path = args.input if args.input.is_absolute() else repository_root / args.input
    output_dir = args.output_dir if args.output_dir.is_absolute() else repository_root / args.output_dir
    ratios = {"train": args.train_ratio, "validation": args.validation_ratio, "test": args.test_ratio}
    report = split_dataset(repository_root, input_path, output_dir, ratios, args.seed)
    overall = report["summary"]["overall"]
    print(f"Wrote speaker-independent splits to {output_dir}")
    print(
        "Records={records}; speakers={speakers}; pitch coverage={pitch_coverage:.1%}; "
        "exact duplicate audio groups={duplicate_audio_groups}; feature errors={feature_errors}".format(**overall)
    )
    for split_name in SPLITS:
        split = report["summary"][split_name]
        print(f"{split_name}: {split['records']} records, {split['speakers']} speakers")


if __name__ == "__main__":
    main()
