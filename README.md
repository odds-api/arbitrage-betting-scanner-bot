# Odds API Arbitrage Scanner

A Python starter project for scanning bookmaker prices from odds-api.net and finding simple arbitrage opportunities.

[Get a free Odds API key](https://odds-api.net/signup?utm_source=github&utm_medium=repo&utm_campaign=odds-api-arbitrage-scanner&utm_content=readme_top_cta) | [Coverage](https://odds-api.net/coverage?utm_source=github&utm_medium=repo&utm_campaign=odds-api-arbitrage-scanner&utm_content=readme_coverage) | [Docs](https://odds-api.net/docs?utm_source=github&utm_medium=repo&utm_campaign=odds-api-arbitrage-scanner&utm_content=readme_docs) | [Pricing](https://odds-api.net/pricing?utm_source=github&utm_medium=repo&utm_campaign=odds-api-arbitrage-scanner&utm_content=readme_pricing)

## What this does

- Loads upcoming sports events and bookmaker odds.
- Finds the best available price for each selection.
- Calculates implied probability and projected arbitrage margin.
- Builds a stake plan for equalized payout.
- Runs without credentials in mock mode.
- Supports live odds-api.net requests with `ODDS_API_KEY`.
- Can send top opportunities to a Discord webhook.

This project is a working starter, not betting advice. Prices move, markets suspend, limits apply, and execution can fail.

## Quickstart

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -e ".[dev]"
python -m odds_api_arbitrage_scanner --mock --stake 100
```

Expected mock output:

```text
1. City FC vs Rovers
   Market: h2h
   Profit: 7.88%
   Implied probability: 0.9270
   Best prices:
   - City FC: 2.58 at Bookmaker B
   - Draw: 3.62 at Bookmaker A
   - Rovers: 3.80 at Bookmaker A
```

## Live API mode

Create a free key:

[https://odds-api.net/signup](https://odds-api.net/signup?utm_source=github&utm_medium=repo&utm_campaign=odds-api-arbitrage-scanner&utm_content=readme_signup)

Then run:

```powershell
$env:ODDS_API_KEY="your_api_key"
$env:ODDS_API_BASE_URL="https://api.odds-api.net/v1"
python -m odds_api_arbitrage_scanner --sport rugby-league --league NRL --market h2h --limit 20 --stake 100
```

For JSON output:

```powershell
python -m odds_api_arbitrage_scanner --mock --format json
```

## Discord alerts

```powershell
$env:DISCORD_WEBHOOK_URL="https://discord.com/api/webhooks/..."
python -m odds_api_arbitrage_scanner --mock --stake 100
```

The alert includes the event, projected margin, best bookmaker for each selection, and stake allocation.

## CLI options

```text
--mock                 Use bundled mock odds.
--sport                Sport filter, for example rugby-league.
--league               League filter, for example NRL.
--market               Market to scan. Default: h2h.
--limit                Maximum events to load. Default: 25.
--stake                Total stake for allocation. Default: 100.
--min-profit           Minimum projected profit percent. Default: 0.
--format table|json    Output format.
--discord-webhook      Optional Discord webhook URL.
```

## How the scanner works

For each event and market, the scanner:

1. Groups outcomes by selection.
2. Keeps the highest decimal odds for each selection.
3. Converts the best prices into implied probability.
4. Flags an opportunity when the implied probability is below 1.0.
5. Calculates stake sizing so each winning selection returns roughly the same payout.

Example formula:

```text
implied_probability = (1 / best_home_odds) + (1 / best_away_odds)
profit_percent = ((1 / implied_probability) - 1) * 100
```

## Project structure

```text
.
├── src/odds_api_arbitrage_scanner/
│   ├── api.py
│   ├── cli.py
│   ├── config.py
│   ├── discord.py
│   ├── mock_data.py
│   └── scanner.py
├── tests/
├── docs/
├── examples/
├── .env.example
├── pyproject.toml
└── README.md
```

## Testing

```powershell
python -m pytest
```

## Useful links

- [Odds API homepage](https://odds-api.net/?utm_source=github&utm_medium=repo&utm_campaign=odds-api-arbitrage-scanner&utm_content=readme_footer_home)
- [Create an API key](https://odds-api.net/signup?utm_source=github&utm_medium=repo&utm_campaign=odds-api-arbitrage-scanner&utm_content=readme_footer_signup)
- [API docs](https://odds-api.net/docs?utm_source=github&utm_medium=repo&utm_campaign=odds-api-arbitrage-scanner&utm_content=readme_footer_docs)
- [Coverage explorer](https://odds-api.net/coverage?utm_source=github&utm_medium=repo&utm_campaign=odds-api-arbitrage-scanner&utm_content=readme_footer_coverage)
- [Pricing](https://odds-api.net/pricing?utm_source=github&utm_medium=repo&utm_campaign=odds-api-arbitrage-scanner&utm_content=readme_footer_pricing)

## Safety

This code is for odds analysis and developer education. It does not place bets. Arbitrage is not risk-free. Odds can change between fetch and execution, accounts can be limited, markets can suspend, results can void, and availability varies by jurisdiction.

## License

MIT
