"""Indicators evaluated only on completed input rows."""
import numpy as np
import pandas as pd


def sma(values: pd.Series, window: int) -> pd.Series:
    if not isinstance(window, int) or window < 1:
        raise ValueError("window must be a positive integer")
    return pd.to_numeric(values, errors="raise").rolling(window, min_periods=window).mean()


def slope(values: pd.Series) -> pd.Series:
    return pd.to_numeric(values, errors="raise").diff()


def distance_from_sma(close: pd.Series, average: pd.Series) -> pd.Series:
    """Signed log(close / moving average); NaN until the average exists."""
    c = pd.to_numeric(close, errors="raise")
    a = pd.to_numeric(average, errors="raise")
    if (c.dropna() <= 0).any() or (a.dropna() <= 0).any():
        raise ValueError("Close and moving average must be positive")
    return np.log(c / a)
