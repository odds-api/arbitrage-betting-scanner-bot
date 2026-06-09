from __future__ import annotations

import argparse
import json
import os
from typing import Any

from .api import OddsApiClient, OddsApiError
from .config import load_settings
from .discord import format_discord_message, post_to_discord
from .mock_data import mock_events
from .scanner import ArbitrageOpportunity, find_arbitrage


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="odds-arb",
        description="Scan odds-api.net bookmaker prices for arbitrage opportunities.",
    )
    parser.add_argument("--mock", action="store_true", help="Use bundled mock odds instead of the live API.")
    parser.add_argument("--sport", default="", help="Sport filter, for example rugby-league.")
    parser.add_argument("--league", default="", help="League filter, for example NRL.")
    parser.add_argument("--market", default="h2h", help="Market to scan. Default: h2h.")
    parser.add_argument("--limit", type=int, default=25, help="Maximum events to load. Default: 25.")
    parser.add_argument("--stake", type=float, default=100.0, help="Total stake for stake allocation. Default: 100.")
    parser.add_argument("--min-profit", type=float, default=0.0, help="Minimum projected profit percent. Default: 0.")
    parser.add_argument("--format", choices=["table", "json"], default="table", help="Output format.")
    parser.add_argument("--discord-webhook", default="", help="Optional Discord webhook URL.")
    return parser


def load_events(args: argparse.Namespace) -> list[dict[str, Any]]:
    settings = load_settings()
    use_mock = args.mock or settings.mock
    if use_mock:
        return mock_events(sport=args.sport, league=args.league, limit=args.limit)

    client = OddsApiClient(api_key=settings.api_key, base_url=settings.base_url)
    event_summaries = client.search_events(sport=args.sport, league=args.league, limit=args.limit)
    events = []
    for summary in event_summaries:
        event_id = str(summary.get("event_id") or summary.get("id") or "").strip()
        if not event_id:
            continue
        odds = client.get_event_odds(event_id, market=args.market)
        merged = {**summary, **odds}
        events.append(merged)
    return events


def opportunity_to_dict(opportunity: ArbitrageOpportunity, *, stake: float) -> dict[str, Any]:
    return {
        "event_id": opportunity.event_id,
        "event_name": opportunity.event_name,
        "sport": opportunity.sport,
        "league": opportunity.league,
        "starts_at": opportunity.starts_at,
        "market": opportunity.market,
        "implied_probability": round(opportunity.implied_probability, 6),
        "profit_percent": round(opportunity.profit_percent, 4),
        "best_prices": [
            {
                "selection": item.selection,
                "bookmaker": item.bookmaker,
                "decimal_odds": item.decimal_odds,
            }
            for item in opportunity.selections
        ],
        "stake_plan": opportunity.stake_plan(stake),
    }


def print_table(opportunities: list[ArbitrageOpportunity], *, stake: float) -> None:
    if not opportunities:
        print("No arbitrage opportunities found.")
        return

    for index, opportunity in enumerate(opportunities, start=1):
        print(f"{index}. {opportunity.event_name}")
        print(f"   Market: {opportunity.market}")
        print(f"   Profit: {opportunity.profit_percent:.2f}%")
        print(f"   Implied probability: {opportunity.implied_probability:.4f}")
        if opportunity.starts_at:
            print(f"   Starts: {opportunity.starts_at}")
        print("   Best prices:")
        for item in opportunity.selections:
            print(f"   - {item.selection}: {item.decimal_odds:.2f} at {item.bookmaker}")
        print(f"   Stake plan for total stake {stake:.2f}:")
        for leg in opportunity.stake_plan(stake):
            print(
                f"   - {leg['selection']}: stake {leg['stake']:.2f} "
                f"for payout {leg['payout']:.2f}"
            )
        print()


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        events = load_events(args)
        opportunities = find_arbitrage(
            events,
            market=args.market,
            min_profit_percent=args.min_profit,
        )
    except OddsApiError as exc:
        print(f"Error: {exc}")
        return 2

    if args.format == "json":
        print(json.dumps([opportunity_to_dict(item, stake=args.stake) for item in opportunities], indent=2))
    else:
        print_table(opportunities, stake=args.stake)

    webhook_url = args.discord_webhook or os.getenv("DISCORD_WEBHOOK_URL", "").strip()
    if webhook_url:
        message = format_discord_message(opportunities, stake=args.stake)
        post_to_discord(webhook_url, message)

    return 0
