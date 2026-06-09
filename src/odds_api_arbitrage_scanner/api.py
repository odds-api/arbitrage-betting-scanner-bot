from __future__ import annotations

from typing import Any

import requests


class OddsApiError(RuntimeError):
    """Raised when the Odds API request fails."""


class OddsApiClient:
    def __init__(self, *, api_key: str, base_url: str = "https://api.odds-api.net/v1", timeout: int = 20):
        self.api_key = api_key.strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _headers(self) -> dict[str, str]:
        if not self.api_key:
            raise OddsApiError("ODDS_API_KEY is required unless ODDS_API_MOCK=1.")
        return {
            "X-API-Key": self.api_key,
            "Accept": "application/json",
        }

    def get_json(self, path: str, params: dict[str, Any] | None = None) -> Any:
        url = f"{self.base_url}/{path.lstrip('/')}"
        try:
            response = requests.get(url, headers=self._headers(), params=params or {}, timeout=self.timeout)
        except requests.RequestException as exc:
            raise OddsApiError(f"Request failed: {exc}") from exc

        if response.status_code >= 400:
            body = response.text[:500]
            raise OddsApiError(f"Odds API returned HTTP {response.status_code}: {body}")

        try:
            return response.json()
        except ValueError as exc:
            raise OddsApiError("Odds API response was not valid JSON.") from exc

    def search_events(self, *, sport: str = "", league: str = "", limit: int = 25) -> list[dict[str, Any]]:
        payload = self.get_json(
            "/events",
            {
                "sport": sport,
                "league": league,
                "limit": limit,
            },
        )
        if isinstance(payload, list):
            return [item for item in payload if isinstance(item, dict)]
        if isinstance(payload, dict):
            items = payload.get("items") or payload.get("events") or payload.get("data") or []
            if isinstance(items, list):
                return [item for item in items if isinstance(item, dict)]
        return []

    def get_event_odds(self, event_id: str, *, market: str = "h2h") -> dict[str, Any]:
        payload = self.get_json(f"/events/{event_id}/odds", {"market": market})
        if isinstance(payload, dict):
            return payload
        return {"event_id": event_id, "bookmakers": []}
