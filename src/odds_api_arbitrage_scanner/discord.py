from __future__ import annotations

import requests

from .scanner import ArbitrageOpportunity


def format_discord_message(opportunities: list[ArbitrageOpportunity], *, stake: float) -> str:
    if not opportunities:
        return "No arbitrage opportunities found in the latest scan."

    lines = [f"Found {len(opportunities)} arbitrage opportunity(s):"]
    for opportunity in opportunities[:5]:
        lines.append("")
        lines.append(f"{opportunity.event_name} - {opportunity.profit_percent:.2f}% projected profit")
        for leg in opportunity.stake_plan(stake):
            lines.append(
                f"- {leg['selection']} at {leg['bookmaker']} "
                f"({leg['odds']}): stake {leg['stake']}, payout {leg['payout']}"
            )
    return "\n".join(lines)


def post_to_discord(webhook_url: str, message: str) -> None:
    if not webhook_url:
        return
    response = requests.post(webhook_url, json={"content": message}, timeout=15)
    response.raise_for_status()
