"""A deterministic software example. All prices and signals are synthetic."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from naturemarket import aggregate_bars, evaluate_fixed_horizon, sma, summarize_events


def synthetic_minutes() -> pd.DataFrame:
    rng = np.random.default_rng(8)
    rows = []
    price = 100.0
    for day in ("2026-01-05", "2026-01-06"):
        for stamp in pd.date_range(f"{day}T14:30:00Z", periods=30, freq="min"):
            opened = price
            price = opened * np.exp(rng.normal(0, .001))
            rows.append({"timestamp": stamp, "session": day, "open": opened,
                         "high": max(opened, price), "low": min(opened, price),
                         "close": price, "volume": 1000.})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    minutes = synthetic_minutes()
    bars = aggregate_bars(minutes, minutes_per_bar=5)
    bars["sma2"] = sma(bars.close, 2)
    chosen = bars[bars.sma2.notna()].iloc[::2]
    signals = pd.DataFrame({"available_at": chosen.end,
                            "side": np.where(chosen.close > chosen.sma2, 1, -1)})
    events = evaluate_fixed_horizon(minutes, signals, horizon_minutes=3,
                                    cost_bps_per_side=1)
    print("SYNTHETIC DATA ONLY")
    print(events[["available_at", "side", "status", "net_return"]].to_string(index=False))
    print(summarize_events(events))
