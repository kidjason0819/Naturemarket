"""Strict minute OHLCV validation; sessions are supplied by the caller."""
from pathlib import Path
import re

import numpy as np
import pandas as pd

REQUIRED = ("timestamp", "session", "open", "high", "low", "close", "volume")
OFFSET = re.compile(r"(?:Z|[+-]\d{2}:?\d{2})$", re.IGNORECASE)


def validate_ohlcv(frame: pd.DataFrame) -> pd.DataFrame:
    """Return sorted UTC minute-open rows, rejecting gaps and malformed prices.

    The caller must assign accurate exchange sessions; this function checks their
    internal continuity but cannot infer a missing first or last market minute.
    """
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Expected a pandas DataFrame")
    missing = set(REQUIRED) - set(frame.columns)
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
    result = frame.loc[:, REQUIRED].copy()
    stamps = result["timestamp"]
    if isinstance(stamps.dtype, pd.DatetimeTZDtype):
        result["timestamp"] = stamps.dt.tz_convert("UTC")
    else:
        if not stamps.astype(str).map(lambda value: bool(OFFSET.search(value))).all():
            raise ValueError("Every timestamp needs an explicit UTC offset or Z")
        result["timestamp"] = pd.to_datetime(stamps, utc=True, errors="raise")
    if result["timestamp"].isna().any():
        raise ValueError("Missing timestamp")
    if not result["timestamp"].eq(result["timestamp"].dt.floor("min")).all():
        raise ValueError("Timestamp must identify the minute open")
    if result["session"].isna().any() or result["session"].astype(str).str.strip().eq("").any():
        raise ValueError("Session labels are required")
    result["session"] = result["session"].astype(str)
    for column in REQUIRED[2:]:
        result[column] = pd.to_numeric(result[column], errors="raise")
    values = result[list(REQUIRED[2:])].to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Prices and volume must be finite")
    if (result[["open", "high", "low", "close"]] <= 0).any().any() or (result.volume < 0).any():
        raise ValueError("Prices must be positive and volume nonnegative")
    if (result.high < result[["open", "low", "close"]].max(axis=1)).any():
        raise ValueError("High is below another OHLC value")
    if (result.low > result[["open", "high", "close"]].min(axis=1)).any():
        raise ValueError("Low is above another OHLC value")
    result = result.sort_values("timestamp").reset_index(drop=True)
    if result.timestamp.duplicated().any():
        raise ValueError("Duplicate minute timestamps")
    for session, group in result.groupby("session", sort=False):
        if not group.timestamp.diff().iloc[1:].eq(pd.Timedelta(minutes=1)).all():
            raise ValueError(f"Session {session} has a gap or interleaved minutes")
    return result


def load_ohlcv_csv(path: str | Path) -> pd.DataFrame:
    """Read a caller-owned CSV with explicit minute-open timestamps and sessions."""
    return validate_ohlcv(pd.read_csv(path))
