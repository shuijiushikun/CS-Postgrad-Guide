"""Preprocessing, segment extraction and sequence construction."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from data_loader import compute_soh


SEGMENTS = {
    "Full": {"v_min": None, "v_max": None, "label": "Full discharge"},
    "S1": {"v_min": 3.85, "v_max": 4.05, "label": "4.05-3.85V"},
    "S2": {"v_min": 3.8, "v_max": 4.2, "label": "4.2-3.8V"},
    "S3": {"v_min": 3.7, "v_max": 3.9, "label": "3.9-3.7V"},
    "S4": {"v_min": 3.6, "v_max": 4.2, "label": "4.2-3.6V"},
}


@dataclass(frozen=True)
class DataSplit:
    X: np.ndarray
    y: np.ndarray
    cycles: np.ndarray


@dataclass(frozen=True)
class ChronologicalSplit:
    train: DataSplit
    val: DataSplit
    test: DataSplit


class FeatureScaler:
    """Train-only standardization for 3D sequence features."""

    def __init__(self):
        self.mean_: np.ndarray | None = None
        self.scale_: np.ndarray | None = None

    def fit(self, X: np.ndarray):
        X = np.asarray(X, dtype=float)
        if X.ndim != 3:
            raise ValueError("FeatureScaler expects X with shape (samples, window, features)")
        flat = X.reshape(-1, X.shape[-1])
        self.mean_ = flat.mean(axis=0)
        scale = flat.std(axis=0)
        self.scale_ = np.where(scale == 0, 1.0, scale)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        if self.mean_ is None or self.scale_ is None:
            raise RuntimeError("FeatureScaler must be fitted before transform")
        X = np.asarray(X, dtype=float)
        return (X - self.mean_) / self.scale_

    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        return self.fit(X).transform(X)


def extract_discharge_segment(cycle_data, v_min: float | None, v_max: float | None, min_points: int = 3):
    """Extract a voltage-bounded discharge segment from one cycle."""
    voltage = np.asarray(cycle_data["voltage"], dtype=float).reshape(-1)
    current = np.asarray(cycle_data["current"], dtype=float).reshape(-1)
    temperature = np.asarray(cycle_data["temperature"], dtype=float).reshape(-1)
    time = np.asarray(cycle_data["time"], dtype=float).reshape(-1)

    n = min(len(voltage), len(current), len(temperature), len(time))
    voltage, current, temperature, time = voltage[:n], current[:n], temperature[:n], time[:n]

    if v_min is None or v_max is None:
        mask = np.ones(n, dtype=bool)
    else:
        low, high = sorted((float(v_min), float(v_max)))
        mask = (voltage >= low) & (voltage <= high)

    # 只取第一段足够长的连续采样点，避免跨过电压区间外的空档积分。
    idx = np.flatnonzero(mask)
    runs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
    mask = next((r for r in runs if len(r) >= min_points), None)
    if mask is None:
        return None

    return {
        "voltage": voltage[mask],
        "current": np.abs(current[mask]),
        "temperature": temperature[mask],
        "time": time[mask],
    }


def extract_segment_features(segment) -> dict[str, float]:
    """Compute duration, integrated capacity and max temperature for a segment."""
    if segment is None:
        raise ValueError("segment is None")

    time = np.asarray(segment["time"], dtype=float).reshape(-1)
    current = np.abs(np.asarray(segment["current"], dtype=float).reshape(-1))
    temperature = np.asarray(segment["temperature"], dtype=float).reshape(-1)

    if len(time) < 2:
        raise ValueError("segment must contain at least two time points")

    order = np.argsort(time)
    time = time[order]
    current = current[order]
    temperature = temperature[order]

    duration_s = float(time[-1] - time[0])
    if duration_s < 0:
        raise ValueError("segment time is not monotonic")

    capacity_ah = float(np.sum(np.diff(time) * (current[1:] + current[:-1]) / 2) / 3600.0)
    temp_max_c = float(np.max(temperature))
    voltage_delta = float(np.max(segment["voltage"]) - np.min(segment["voltage"]))

    return {
        "duration_s": duration_s,
        "capacity_ah": capacity_ah,
        "temp_max_c": temp_max_c,
        "voltage_delta": voltage_delta,
    }


def extract_features_all_cycles(df, segment_name: str = "S2", min_points: int = 5):
    """Extract per-cycle features, SOH and cycle numbers for one battery DataFrame."""
    if segment_name not in SEGMENTS:
        raise KeyError(f"Unknown segment {segment_name}. Available: {list(SEGMENTS)}")

    segment_cfg = SEGMENTS[segment_name]
    rows = []
    capacities = []
    cycles = []

    for _, row in df.sort_values("cycle").iterrows():
        segment = extract_discharge_segment(row, segment_cfg["v_min"], segment_cfg["v_max"], min_points=min_points)
        if segment is None:
            continue
        try:
            features = extract_segment_features(segment)
        except ValueError:
            continue

        rows.append([features["duration_s"], features["capacity_ah"], features["temp_max_c"]])
        capacities.append(float(row["capacity"]))
        cycles.append(int(row["cycle"]))

    if not rows:
        raise ValueError(f"No valid cycles for segment {segment_name}")

    # 按同一块电池最初五次有效放电定参考容量，避免更换电压片段时改变标签尺度。
    ref = float(df.sort_values("cycle")["capacity"].iloc[:5].mean())
    soh, _ = compute_soh(capacities, ref)
    return np.asarray(rows, dtype=float), soh.astype(float), np.asarray(cycles, dtype=int)


def create_sequences(features, soh, cycles=None, window_size: int = 5):
    """Create sliding-window samples and target cycle numbers."""
    features = np.asarray(features, dtype=float)
    soh = np.asarray(soh, dtype=float).reshape(-1)
    if cycles is None:
        cycles = np.arange(1, len(soh) + 1)
    cycles = np.asarray(cycles, dtype=int).reshape(-1)

    if len(features) != len(soh) or len(soh) != len(cycles):
        raise ValueError("features, soh and cycles must have the same length")
    if len(features) <= window_size:
        raise ValueError("not enough cycles to create sequences")

    X, y, target_cycles = [], [], []
    for start in range(len(features) - window_size):
        target_idx = start + window_size
        X.append(features[start:target_idx])
        y.append(soh[target_idx])
        target_cycles.append(cycles[target_idx])
    return np.asarray(X, dtype=float), np.asarray(y, dtype=float), np.asarray(target_cycles, dtype=int)


def split_chronological(X, y, cycles, train_ratio: float = 0.7, val_ratio: float = 0.15) -> ChronologicalSplit:
    """Split samples by chronological order."""
    X = np.asarray(X)
    y = np.asarray(y)
    cycles = np.asarray(cycles)
    n = len(y)
    if not (len(X) == n and len(cycles) == n):
        raise ValueError("X, y and cycles must have the same sample count")
    if n < 3:
        raise ValueError("need at least three samples to split")

    train_end = max(1, int(n * train_ratio))
    val_end = max(train_end + 1, train_end + int(n * val_ratio))
    val_end = min(val_end, n - 1)

    return ChronologicalSplit(
        train=DataSplit(X[:train_end], y[:train_end], cycles[:train_end]),
        val=DataSplit(X[train_end:val_end], y[train_end:val_end], cycles[train_end:val_end]),
        test=DataSplit(X[val_end:], y[val_end:], cycles[val_end:]),
    )
