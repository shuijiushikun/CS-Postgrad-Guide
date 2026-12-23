"""Data loading utilities for NASA battery SOH experiments."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_DIRS = [
    PROJECT_ROOT / "data" / "nasa",
]


def _first_scalar(value):
    arr = np.asarray(value)
    if arr.size == 0:
        return None
    return arr.reshape(-1)[0]


def _as_1d_float(value) -> np.ndarray:
    return np.asarray(value, dtype=float).reshape(-1)


def find_nasa_mat(battery_id: str, data_dir: str | Path | None = None) -> Path:
    """Find a NASA battery .mat file in project data dir or specified directory."""
    search_dirs: Iterable[Path]
    if data_dir is None:
        search_dirs = DEFAULT_DATA_DIRS
    else:
        configured = Path(data_dir)
        if not configured.is_absolute():
            configured = PROJECT_ROOT / configured
        search_dirs = [configured]

    for directory in search_dirs:
        candidate = directory / f"{battery_id}.mat"
        if candidate.exists():
            return candidate

    searched = ", ".join(str(p) for p in search_dirs)
    raise FileNotFoundError(f"Cannot find {battery_id}.mat. Searched: {searched}")


def load_nasa_battery(battery_id: str, data_dir: str | Path | None = None) -> pd.DataFrame:
    """Load discharge cycles from a NASA battery .mat file.

    Returns a DataFrame with one row per discharge cycle and array-valued columns:
    ``voltage``, ``current``, ``temperature`` and ``time``.
    """
    try:
        from scipy.io import loadmat
    except ImportError as exc:  # pragma: no cover - environment guidance
        raise ImportError("scipy is required to load NASA .mat files. Run: pip install -r requirements.txt") from exc

    mat_path = find_nasa_mat(battery_id, data_dir)
    raw = loadmat(mat_path, squeeze_me=True, struct_as_record=False)
    if battery_id not in raw:
        raise KeyError(f"{battery_id} not found in {mat_path}")

    # NASA files are MATLAB structs. With squeeze_me=True, scipy exposes them as
    # mat_struct objects, which is less fragile than deeply nested object arrays.
    battery = raw[battery_id]
    cycles = np.atleast_1d(battery.cycle)
    records = []
    discharge_index = 0

    for cycle in cycles:
        cycle_type = str(cycle.type)
        if cycle_type != "discharge":
            continue

        data = cycle.data
        required = ["Voltage_measured", "Current_measured", "Temperature_measured", "Time", "Capacity"]
        if not all(hasattr(data, key) for key in required):
            continue

        voltage = _as_1d_float(data.Voltage_measured)
        current = np.abs(_as_1d_float(data.Current_measured))
        temperature = _as_1d_float(data.Temperature_measured)
        time = _as_1d_float(data.Time)
        capacity = float(_first_scalar(data.Capacity))

        n = min(len(voltage), len(current), len(temperature), len(time))
        if n < 2 or not np.isfinite(capacity) or capacity <= 0:
            continue

        discharge_index += 1
        records.append(
            {
                "battery_id": battery_id,
                "cycle": discharge_index,
                "voltage": voltage[:n],
                "current": current[:n],
                "temperature": temperature[:n],
                "time": time[:n],
                "capacity": capacity,
            }
        )

    if not records:
        raise ValueError(f"No valid discharge cycles found for {battery_id} in {mat_path}")

    return pd.DataFrame(records)


def compute_soh(capacity_series, rated_capacity: float | None = None):
    """Compute SOH from capacity values.

    ``rated_capacity`` defaults to the mean of the first five valid capacities.
    """
    capacities = np.asarray(capacity_series, dtype=float).reshape(-1)
    capacities = capacities[np.isfinite(capacities)]
    if capacities.size == 0:
        raise ValueError("capacity_series contains no finite values")

    if rated_capacity is None:
        rated_capacity = float(np.mean(capacities[: min(5, len(capacities))]))
    if rated_capacity <= 0:
        raise ValueError("rated_capacity must be positive")

    soh = np.clip(capacities / rated_capacity, 0.0, 1.0)
    return soh, rated_capacity
