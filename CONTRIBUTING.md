# Contributing

Contributions are welcome for examples, tests, odds normalization helpers, and docs.

Please keep examples focused on API usage, odds comparison, stake sizing, alerting, and responsible analysis. Do not describe arbitrage or positive EV betting as guaranteed profit.

## Local Setup

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -e ".[dev]"
python -m pytest
```

## Pull Requests

- Keep API keys out of commits.
- Add tests for scanner math changes.
- Use mock data for examples that should run in CI.
- Keep links back to odds-api.net UTM-tagged.
