from __future__ import annotations

from typing import Any


MOCK_EVENTS: list[dict[str, Any]] = [
    {
        "event_id": "nrl-broncos-storm",
        "sport": "rugby-league",
        "league": "NRL",
        "name": "Brisbane Broncos vs Melbourne Storm",
        "start_time": "2026-06-12T09:50:00Z",
        "bookmakers": [
            {
                "key": "bookmaker_a",
                "title": "Bookmaker A",
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Brisbane Broncos", "price": 2.12},
                            {"name": "Melbourne Storm", "price": 1.86},
                        ],
                    }
                ],
            },
            {
                "key": "bookmaker_b",
                "title": "Bookmaker B",
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Brisbane Broncos", "price": 2.02},
                            {"name": "Melbourne Storm", "price": 1.95},
                        ],
                    }
                ],
            },
        ],
    },
    {
        "event_id": "afl-blues-pies",
        "sport": "aussie-rules",
        "league": "AFL",
        "name": "Carlton Blues vs Collingwood Magpies",
        "start_time": "2026-06-13T09:20:00Z",
        "bookmakers": [
            {
                "key": "bookmaker_a",
                "title": "Bookmaker A",
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Carlton Blues", "price": 1.72},
                            {"name": "Collingwood Magpies", "price": 2.16},
                        ],
                    }
                ],
            },
            {
                "key": "bookmaker_c",
                "title": "Bookmaker C",
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "Carlton Blues", "price": 1.69},
                            {"name": "Collingwood Magpies", "price": 2.08},
                        ],
                    }
                ],
            },
        ],
    },
    {
        "event_id": "soccer-city-rovers",
        "sport": "soccer",
        "league": "A-League",
        "name": "City FC vs Rovers",
        "start_time": "2026-06-14T08:00:00Z",
        "bookmakers": [
            {
                "key": "bookmaker_a",
                "title": "Bookmaker A",
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "City FC", "price": 2.44},
                            {"name": "Draw", "price": 3.62},
                            {"name": "Rovers", "price": 3.80},
                        ],
                    }
                ],
            },
            {
                "key": "bookmaker_b",
                "title": "Bookmaker B",
                "markets": [
                    {
                        "key": "h2h",
                        "outcomes": [
                            {"name": "City FC", "price": 2.58},
                            {"name": "Draw", "price": 3.48},
                            {"name": "Rovers", "price": 3.55},
                        ],
                    }
                ],
            },
        ],
    },
]


def mock_events(*, sport: str = "", league: str = "", limit: int = 25) -> list[dict[str, Any]]:
    sport_filter = sport.strip().lower()
    league_filter = league.strip().lower()
    items = []
    for event in MOCK_EVENTS:
        if sport_filter and str(event.get("sport", "")).lower() != sport_filter:
            continue
        if league_filter and str(event.get("league", "")).lower() != league_filter:
            continue
        items.append(event)
    return items[:limit]
