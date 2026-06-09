# API Notes

The scanner is designed around the odds-api.net public API:

```text
ODDS_API_BASE_URL=https://api.odds-api.net/v1
```

It expects:

- `GET /events` to return event summaries.
- `GET /events/{event_id}/odds` to return bookmaker odds for a single event.
- API key authentication through `X-API-Key`.

The scanner normalizes common response keys for events, bookmakers, markets, and outcomes so examples stay readable.

## Environment

```text
ODDS_API_KEY=your_api_key
ODDS_API_BASE_URL=https://api.odds-api.net/v1
ODDS_API_MOCK=0
```

Create a key:

https://odds-api.net/signup?utm_source=github&utm_medium=repo&utm_campaign=odds-api-arbitrage-scanner&utm_content=api_notes_signup
