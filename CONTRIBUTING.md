# Contributing

Please open an issue before a substantial design change. Contributions should include a small, reproducible example and tests for session boundaries, missing data, and future-data leakage where relevant.

1. Create a local branch and install with `python -m pip install -e .`.
2. Run `python -m unittest discover -s tests -v`.
3. Explain the data source, licence, timestamp convention, assumptions, and limitations in the change description.
4. Keep research findings separate from software tests. Synthetic examples must be labelled synthetic; historical backtests must never be described as live results.

Do not submit API keys, account information, personal trade records, licensed raw market data, private strategy rules, or generated reports. Use placeholders in examples. This repository does not accept broker-order execution code.
