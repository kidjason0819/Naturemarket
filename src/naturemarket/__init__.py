"""Research-only building blocks for minute OHLCV and historical event studies."""

from .backtest import evaluate_fixed_horizon, summarize_events
from .bars import aggregate_bars
from .indicators import distance_from_sma, slope, sma
from .schema import load_ohlcv_csv, validate_ohlcv

__all__ = ["aggregate_bars", "distance_from_sma", "evaluate_fixed_horizon",
           "load_ohlcv_csv", "slope", "sma", "summarize_events", "validate_ohlcv"]
