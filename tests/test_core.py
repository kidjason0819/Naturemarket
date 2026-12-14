import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from naturemarket import (aggregate_bars, distance_from_sma, evaluate_fixed_horizon,
                          sma, summarize_events, validate_ohlcv)


def minutes():
    rows = []
    for day, prices in (("2026-01-05", [100, 101, 102, 103, 104, 105]),
                        ("2026-01-06", [106, 105, 104, 103, 102, 101])):
        for stamp, price in zip(pd.date_range(f"{day}T14:30:00Z", periods=6, freq="min"), prices):
            rows.append({"timestamp": stamp, "session": day, "open": price,
                         "high": price + 1, "low": price - 1,
                         "close": price, "volume": 10})
    return pd.DataFrame(rows)


class ValidationTest(unittest.TestCase):
    def test_requires_offsets_and_complete_internal_minutes(self):
        raw = minutes()
        self.assertEqual(len(validate_ohlcv(raw)), 12)
        naive = raw.copy()
        naive["timestamp"] = naive.timestamp.dt.tz_localize(None)
        with self.assertRaisesRegex(ValueError, "offset"):
            validate_ohlcv(naive)
        with self.assertRaisesRegex(ValueError, "gap"):
            validate_ohlcv(raw.drop(index=2))

    def test_completed_bars_stay_inside_session(self):
        bars = aggregate_bars(minutes(), 5)
        self.assertEqual(len(bars), 2)
        self.assertTrue(bars.complete.all())
        self.assertEqual(bars.iloc[0].end, pd.Timestamp("2026-01-05T14:35:00Z"))
        self.assertEqual(len(aggregate_bars(minutes(), 5, include_partial=True)), 4)

    def test_indicator_waits_for_complete_window(self):
        values = pd.Series([100., 102., 101.])
        average = sma(values, 2)
        self.assertTrue(pd.isna(average.iloc[0]))
        self.assertEqual(average.iloc[1], 101.)
        self.assertGreater(distance_from_sma(values, average).iloc[1], 0)


class BacktestTest(unittest.TestCase):
    def test_next_open_cost_and_censored_session(self):
        marks = pd.DataFrame({"available_at": ["2026-01-05T14:32:00Z",
                                               "2026-01-05T14:35:00Z"], "side": [1, -1]})
        events = evaluate_fixed_horizon(minutes(), marks, horizon_minutes=2,
                                        cost_bps_per_side=5)
        self.assertEqual(events.status.tolist(), ["evaluated", "censored_session_end"])
        self.assertEqual(events.iloc[0].entry, 102.)
        self.assertEqual(events.iloc[0]["exit"], 103.)
        self.assertAlmostEqual(events.iloc[0].net_return, 103/102 - 1 - .001)
        self.assertEqual(summarize_events(events)["evaluated"], 1)

    def test_overlapping_signals_are_skipped(self):
        marks = pd.DataFrame({"available_at": ["2026-01-05T14:31:00Z",
                                               "2026-01-05T14:32:00Z"], "side": [1, -1]})
        events = evaluate_fixed_horizon(minutes(), marks, horizon_minutes=3)
        self.assertEqual(events.status.tolist(), ["evaluated", "overlap_skipped"])
        concurrent = evaluate_fixed_horizon(minutes(), marks, horizon_minutes=3, allow_overlap=True)
        self.assertEqual(concurrent.status.tolist(), ["evaluated", "evaluated"])
        self.assertIsNone(summarize_events(concurrent)["max_drawdown"])

    def test_no_signals_is_a_valid_empty_study(self):
        empty = pd.DataFrame(columns=["available_at", "side"])
        self.assertEqual(summarize_events(evaluate_fixed_horizon(minutes(), empty, 2))["evaluated"], 0)


if __name__ == "__main__":
    unittest.main()
