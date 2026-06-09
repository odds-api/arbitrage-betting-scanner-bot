from odds_api_arbitrage_scanner.mock_data import mock_events
from odds_api_arbitrage_scanner.scanner import decimal_odds, find_arbitrage


def test_decimal_odds_keeps_decimal_prices():
    assert decimal_odds(2.1) == 2.1


def test_decimal_odds_converts_american_prices():
    assert decimal_odds(150) == 2.5
    assert round(decimal_odds(-200), 2) == 1.5


def test_find_arbitrage_finds_mock_nrl_opportunity():
    events = mock_events(sport="rugby-league", league="NRL")
    opportunities = find_arbitrage(events, market="h2h")

    assert len(opportunities) == 1
    opportunity = opportunities[0]
    assert opportunity.event_name == "Brisbane Broncos vs Melbourne Storm"
    assert opportunity.profit_percent > 1
    assert {item.selection for item in opportunity.selections} == {
        "Brisbane Broncos",
        "Melbourne Storm",
    }


def test_stake_plan_allocates_total_stake():
    opportunity = find_arbitrage(mock_events(sport="rugby-league", league="NRL"))[0]
    plan = opportunity.stake_plan(100)

    assert len(plan) == 2
    assert abs(sum(float(item["stake"]) for item in plan) - 100) < 0.02
    payouts = [float(item["payout"]) for item in plan]
    assert max(payouts) - min(payouts) < 0.02
