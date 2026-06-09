from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable


@dataclass(frozen=True)
class OutcomePrice:
    event_id: str
    event_name: str
    sport: str
    league: str
    starts_at: str
    market: str
    selection: str
    bookmaker: str
    decimal_odds: float


@dataclass(frozen=True)
class ArbitrageOpportunity:
    event_id: str
    event_name: str
    sport: str
    league: str
    starts_at: str
    market: str
    implied_probability: float
    profit_percent: float
    selections: list[OutcomePrice] = field(default_factory=list)

    def stake_plan(self, total_stake: float) -> list[dict[str, float | str]]:
        stake = max(float(total_stake), 0.0)
        if stake <= 0:
            return []
        plan = []
        for outcome in self.selections:
            amount = stake / (outcome.decimal_odds * self.implied_probability)
            payout = amount * outcome.decimal_odds
            plan.append(
                {
                    "selection": outcome.selection,
                    "bookmaker": outcome.bookmaker,
                    "odds": round(outcome.decimal_odds, 4),
                    "stake": round(amount, 2),
                    "payout": round(payout, 2),
                }
            )
        return plan


def decimal_odds(value: Any) -> float | None:
    if value is None:
        return None
    try:
        price = float(value)
    except (TypeError, ValueError):
        return None

    # Decimal odds usually sit between 1.01 and 20. Larger integer-like values
    # are commonly American odds in API responses, so convert those.
    if price >= 100 and price.is_integer():
        return 1 + (price / 100)
    if price <= -100 and price.is_integer():
        return 1 + (100 / abs(price))
    if price <= 1:
        return None
    return price


def normalize_selection(value: Any) -> str:
    return " ".join(str(value or "").strip().lower().split())


def event_id(event: dict[str, Any]) -> str:
    return str(event.get("event_id") or event.get("id") or event.get("key") or "").strip()


def event_name(event: dict[str, Any]) -> str:
    direct = event.get("name") or event.get("title") or event.get("event_name")
    if direct:
        return str(direct)
    home = event.get("home_team") or event.get("home")
    away = event.get("away_team") or event.get("away")
    if home and away:
        return f"{home} vs {away}"
    return event_id(event) or "Unknown event"


def event_start(event: dict[str, Any]) -> str:
    return str(event.get("start_time") or event.get("commence_time") or event.get("starts_at") or "")


def bookmaker_name(bookmaker: dict[str, Any]) -> str:
    return str(
        bookmaker.get("title")
        or bookmaker.get("name")
        or bookmaker.get("key")
        or bookmaker.get("bookmaker")
        or "Unknown bookmaker"
    )


def market_key(market: dict[str, Any]) -> str:
    return str(market.get("key") or market.get("market") or market.get("name") or "h2h")


def extract_price(outcome: dict[str, Any]) -> float | None:
    for key in ("price", "odds", "decimal_odds", "decimalOdds"):
        price = decimal_odds(outcome.get(key))
        if price:
            return price
    return None


def iter_outcomes(event: dict[str, Any]) -> Iterable[OutcomePrice]:
    bookmakers = event.get("bookmakers") or event.get("sportsbooks") or event.get("odds") or []
    if not isinstance(bookmakers, list):
        return

    base = {
        "event_id": event_id(event),
        "event_name": event_name(event),
        "sport": str(event.get("sport") or event.get("sport_key") or ""),
        "league": str(event.get("league") or event.get("competition") or ""),
        "starts_at": event_start(event),
    }

    for bookmaker in bookmakers:
        if not isinstance(bookmaker, dict):
            continue
        markets = bookmaker.get("markets") or bookmaker.get("market_odds") or []
        if isinstance(markets, dict):
            markets = [{"key": key, "outcomes": value} for key, value in markets.items()]
        if not isinstance(markets, list):
            continue
        for market in markets:
            if not isinstance(market, dict):
                continue
            outcomes = market.get("outcomes") or market.get("selections") or market.get("prices") or []
            if not isinstance(outcomes, list):
                continue
            for outcome in outcomes:
                if not isinstance(outcome, dict):
                    continue
                selection = outcome.get("name") or outcome.get("selection") or outcome.get("team") or outcome.get("label")
                price = extract_price(outcome)
                if not selection or price is None:
                    continue
                yield OutcomePrice(
                    **base,
                    market=market_key(market),
                    selection=str(selection),
                    bookmaker=bookmaker_name(bookmaker),
                    decimal_odds=price,
                )


def find_arbitrage(
    events: Iterable[dict[str, Any]],
    *,
    market: str = "h2h",
    min_profit_percent: float = 0.0,
) -> list[ArbitrageOpportunity]:
    opportunities: list[ArbitrageOpportunity] = []
    market_filter = market.strip().lower()

    for event in events:
        best_by_selection: dict[str, OutcomePrice] = {}
        for outcome in iter_outcomes(event):
            if market_filter and outcome.market.strip().lower() != market_filter:
                continue
            key = normalize_selection(outcome.selection)
            current = best_by_selection.get(key)
            if current is None or outcome.decimal_odds > current.decimal_odds:
                best_by_selection[key] = outcome

        if len(best_by_selection) < 2:
            continue

        selections = list(best_by_selection.values())
        implied = sum(1 / item.decimal_odds for item in selections)
        if implied <= 0:
            continue
        profit_percent = ((1 / implied) - 1) * 100
        if profit_percent >= min_profit_percent:
            first = selections[0]
            opportunities.append(
                ArbitrageOpportunity(
                    event_id=first.event_id,
                    event_name=first.event_name,
                    sport=first.sport,
                    league=first.league,
                    starts_at=first.starts_at,
                    market=first.market,
                    implied_probability=implied,
                    profit_percent=profit_percent,
                    selections=sorted(selections, key=lambda item: item.selection),
                )
            )

    return sorted(opportunities, key=lambda item: item.profit_percent, reverse=True)
