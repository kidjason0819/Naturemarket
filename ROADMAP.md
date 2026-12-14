# Roadmap

NatureMarket publishes reusable research infrastructure. Specific trading rules, private data, broker credentials, and order execution are outside this repository.

## 0.1.0 — public baseline

- Timezone-aware minute OHLCV checks with caller-supplied session labels.
- Completed session-local bars, simple indicators, and fixed-horizon event evaluation.
- Synthetic example, unit tests, packaging, and CI.

## Next milestones (planned)

1. **Session calendars:** optional exchange-calendar adapter, early-close checks, and tests for daylight-saving changes. A caller-supplied session remains available for other markets.
2. **Data quality reports:** explicit gap, duplicate, adjustment, and source-provenance summaries without bundling licensed market data.
3. **Evaluation reports:** uncertainty intervals grouped by trading day, clear treatment of overlapping events, and baseline comparisons.
4. **Documentation:** more synthetic examples for completed-bar timing, censored outcomes, and assumed costs.

Each feature will have tests and documentation before it is listed as implemented. The roadmap does not promise a trading edge or a release date.
