"""Historical fixed-horizon event study; no order or broker functionality."""
import numpy as np
import pandas as pd

from .schema import validate_ohlcv


def evaluate_fixed_horizon(minutes: pd.DataFrame, signals: pd.DataFrame,
                           horizon_minutes: int, cost_bps_per_side: float = 0,
                           allow_overlap: bool = False) -> pd.DataFrame:
    """Use a completed signal timestamp to enter at the next minute open.

    `available_at` must match a minute open exactly. Outcomes must finish in the
    same supplied session. Cost is a symmetric round-trip assumption in basis
    points per side; results are hypothetical simple returns, not actual fills.
    """
    if not isinstance(horizon_minutes, int) or horizon_minutes < 1:
        raise ValueError("horizon_minutes must be a positive integer")
    if not np.isfinite(cost_bps_per_side) or cost_bps_per_side < 0:
        raise ValueError("cost_bps_per_side must be nonnegative and finite")
    if not {"available_at", "side"}.issubset(signals.columns):
        raise ValueError("Signals require available_at and side")
    data = validate_ohlcv(minutes)
    marks = signals[["available_at", "side"]].copy()
    if not isinstance(marks.available_at.dtype, pd.DatetimeTZDtype):
        text = marks.available_at.astype(str)
        if not text.str.contains(r"(?:Z|[+-]\d{2}:?\d{2})$", regex=True).all():
            raise ValueError("Signal times need UTC offsets")
    marks["available_at"] = pd.to_datetime(marks.available_at, utc=True, errors="raise")
    if marks.available_at.isna().any() or marks.available_at.duplicated().any():
        raise ValueError("Signal times must be present and unique")
    if not marks.side.isin((-1, 1)).all():
        raise ValueError("Signal side must be +1 or -1")
    marks = marks.sort_values("available_at").reset_index(drop=True)
    lookup = {stamp: i for i, stamp in enumerate(data.timestamp)}
    last_exit = -1
    rows = []
    for mark in marks.itertuples(index=False):
        j = lookup.get(mark.available_at)
        row = {"available_at": mark.available_at, "side": int(mark.side),
               "status": None, "overlap_allowed": bool(allow_overlap),
               "entry_at": pd.NaT, "exit_at": pd.NaT,
               "entry": np.nan, "exit": np.nan, "gross_return": np.nan,
               "net_return": np.nan, "max_adverse_return": np.nan}
        if j is None:
            row["status"] = "no_entry_minute"
        elif j + horizon_minutes > len(data) or not data.session.iloc[j:j+horizon_minutes].eq(data.session.iloc[j]).all():
            row["status"] = "censored_session_end"
        elif not allow_overlap and j <= last_exit:
            row["status"] = "overlap_skipped"
        else:
            end = j + horizon_minutes - 1
            entry = float(data.open.iloc[j])
            exit_price = float(data.close.iloc[end])
            gross = int(mark.side) * (exit_price / entry - 1)
            net = gross - 2 * cost_bps_per_side / 10000
            adverse = (float(data.low.iloc[j:end+1].min()) / entry - 1 if mark.side == 1
                       else 1 - float(data.high.iloc[j:end+1].max()) / entry)
            row.update(status="evaluated", entry_at=data.timestamp.iloc[j],
                       exit_at=data.timestamp.iloc[end] + pd.Timedelta(minutes=1),
                       entry=entry, exit=exit_price, gross_return=gross,
                       net_return=net, max_adverse_return=adverse)
            if not allow_overlap:
                last_exit = end
        rows.append(row)
    return pd.DataFrame(rows, columns=("available_at", "side", "status", "overlap_allowed",
                                      "entry_at", "exit_at", "entry", "exit", "gross_return",
                                      "net_return", "max_adverse_return"))


def summarize_events(events: pd.DataFrame) -> dict:
    """Summarize event returns; drawdown is for a sequential non-overlap run."""
    if not {"status", "net_return"}.issubset(events.columns):
        raise ValueError("Expected evaluated event table")
    done = events[events.status == "evaluated"]
    if done.empty:
        return {"events": len(events), "evaluated": 0, "positive_net_fraction": None,
                "mean_net_return": None, "max_drawdown": None}
    net = done.net_return.to_numpy(dtype=float)
    if not np.isfinite(net).all() or (net <= -1).any():
        raise ValueError("Invalid return sequence")
    drawdown = None
    if "overlap_allowed" not in done or not done.overlap_allowed.any():
        equity = np.r_[1., np.cumprod(1 + net)]
        drawdown = float((equity / np.maximum.accumulate(equity) - 1).min())
    return {"events": len(events), "evaluated": len(done),
            "positive_net_fraction": float((net > 0).mean()),
            "mean_net_return": float(net.mean()),
            "max_drawdown": drawdown}
