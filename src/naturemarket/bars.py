"""Session-local completed bar aggregation."""
import pandas as pd

from .schema import validate_ohlcv


def aggregate_bars(minutes: pd.DataFrame, minutes_per_bar: int,
                   include_partial: bool = False) -> pd.DataFrame:
    """Anchor bars to each supplied session's first minute; end is exclusive."""
    if not isinstance(minutes_per_bar, int) or minutes_per_bar < 1:
        raise ValueError("minutes_per_bar must be a positive integer")
    data = validate_ohlcv(minutes)
    data["slot"] = data.groupby("session", sort=False).cumcount()
    data["bucket"] = data.slot // minutes_per_bar
    bars = data.groupby(["session", "bucket"], sort=False).agg(
        start=("timestamp", "first"), open=("open", "first"), high=("high", "max"),
        low=("low", "min"), close=("close", "last"), volume=("volume", "sum"),
        last_minute=("timestamp", "last"), count=("close", "size")).reset_index()
    bars["end"] = bars.last_minute + pd.Timedelta(minutes=1)
    bars["complete"] = bars["count"].eq(minutes_per_bar)
    if not include_partial:
        bars = bars[bars.complete]
    return bars.drop(columns="last_minute").reset_index(drop=True)
