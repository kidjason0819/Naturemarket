# NatureMarket

NatureMarket is a research-only toolkit for checking minute OHLCV data, building completed bars, calculating simple indicators, and evaluating **user-supplied** signals. The public package contains no broker connection, order execution, private strategy, or market data.

## Implemented

- Validate timezone-aware minute OHLCV and continuous, explicitly labelled sessions.
- Aggregate only completed bars within a session; partial bars are excluded by default.
- Calculate a simple moving average, its change, and closing-price distance from it.
- Evaluate user-supplied long/short events from the **next minute's open** to a fixed future close. Missing same-session outcomes are censored. Assumed costs and non-overlapping events are supported.
- Report event count, positive net-result fraction, mean net result, and event-sequence maximum drawdown for non-overlapping events.

## Planned, not implemented

- Exchange-calendar-aware session assignment and partial trading day handling.
- Live feeds, order-book analysis, probability calibration, and portfolio-level risk models.
- Broker integrations and real trading are **outside the public package's scope**.

## Install

Python 3.10 or newer:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
```

The package depends on NumPy and pandas. It downloads no data and requires no API keys.

## Development

Every push and pull request runs package installation, tests, the synthetic example, and a wheel build on Linux and Windows. See [ROADMAP.md](ROADMAP.md) for planned work and [CHANGELOG.md](CHANGELOG.md) for released functionality.

## Run the synthetic example

```bash
python examples/synthetic_demo.py
```

The example creates artificial prices and signals. Its output is a software demonstration, **not measured market performance**.

## Use your own data

Provide a DataFrame or CSV with `timestamp,session,open,high,low,close,volume`. `timestamp` is the **minute open**, with an explicit UTC offset; each `session` is one continuous sequence of minutes in chronological order. Assign and verify sessions using your own exchange calendar and data licence before analysis.

```python
import pandas as pd
from naturemarket import aggregate_bars, evaluate_fixed_horizon, load_ohlcv_csv, summarize_events

minutes = load_ohlcv_csv("your_minutes.csv")
bars = aggregate_bars(minutes, minutes_per_bar=5)
signals = pd.DataFrame({"available_at": bars["end"].iloc[1:3], "side": [1, -1]})
events = evaluate_fixed_horizon(minutes, signals, horizon_minutes=5, cost_bps_per_side=1)
print(summarize_events(events))
```

Signals must be based only on information available at `available_at`. Results use historical OHLCV, assumed next-minute-open fills and costs; they are not executable quotes, actual trades, or investment advice. See [CONTRIBUTING.md](CONTRIBUTING.md) for review and data rules.

## Licence

MIT. See [LICENSE](LICENSE).
