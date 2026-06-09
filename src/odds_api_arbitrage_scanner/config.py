from __future__ import annotations

import os
from dataclasses import dataclass


def env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    api_key: str
    base_url: str
    mock: bool
    discord_webhook_url: str


def load_settings() -> Settings:
    return Settings(
        api_key=os.getenv("ODDS_API_KEY", "").strip(),
        base_url=os.getenv("ODDS_API_BASE_URL", "https://api.odds-api.net/v1").strip().rstrip("/"),
        mock=env_bool("ODDS_API_MOCK", False),
        discord_webhook_url=os.getenv("DISCORD_WEBHOOK_URL", "").strip(),
    )
