"""Print the numbers for a specific account configuration.

Run: python3 -m t212_invest.report
"""

from __future__ import annotations

from .costs import (
    Instrument,
    Venue,
    annual_cost_drag,
    round_trip_cost,
)
from .projection import (
    ISA_ANNUAL_ALLOWANCE,
    breakeven_return,
    isa_overflow,
    project,
    volatility_drag,
)

ACCOUNT_CURRENCY = "GBP"
#: Interest paid on uninvested GBP. This is the floor any strategy must clear.
CASH_RATE = 0.038

#: The same underlying index, bought three ways. The difference between the
#: first two is the listing line, not the investment.
INSTRUMENTS = [
    Instrument("VUAG.L  (S&P 500 UCITS, GBP line)", "GBP", Venue.UCITS_ETF, 0.0005),
    Instrument("VUAA    (same fund, USD line)", "USD", Venue.UCITS_ETF, 0.0005),
    Instrument("US single stock", "USD", Venue.OTHER, 0.0010),
    Instrument("UK single stock", "GBP", Venue.UK_SHARE, 0.0020),
]

NOTIONAL = 10_000.0


def _pct(x: float, dp: int = 2) -> str:
    return f"{x * 100:.{dp}f}%"


def _gbp(x: float) -> str:
    return f"£{x:,.0f}"


def _rule(title: str) -> None:
    print(f"\n{title}\n{'-' * len(title)}")


def cost_of_one_round_trip() -> dict[str, float]:
    _rule(f"1. Cost of one round trip ({_gbp(NOTIONAL)} in, then out)")
    print(f"{'instrument':<38} {'cost':>8} {'in £':>10}")
    costs = {}
    for inst in INSTRUMENTS:
        c = round_trip_cost(NOTIONAL, inst, ACCOUNT_CURRENCY)
        costs[inst.ticker] = c
        print(f"{inst.ticker:<38} {_pct(c):>8} {_gbp(c * NOTIONAL):>10}")
    gbp_line = costs[INSTRUMENTS[0].ticker]
    usd_line = costs[INSTRUMENTS[1].ticker]
    print(
        f"\n  Same fund, same index, same risk. The GBP line costs "
        f"{_pct(usd_line - gbp_line)} less per round trip,\n"
        f"  purely because no currency conversion happens."
    )
    return costs


def cost_of_turnover(per_round_trip: float) -> None:
    _rule("2. What trading frequency costs per year (GBP-line ETF)")
    print(f"{'style':<34} {'round trips/yr':>14} {'annual drag':>12}")
    for style, turnover in [
        ("buy and hold", 0.0),
        ("rebalance quarterly", 4.0),
        ("rebalance monthly", 12.0),
        ("weekly signal strategy", 52.0),
        ("daily signal strategy", 252.0),
    ]:
        drag = annual_cost_drag(turnover, per_round_trip)
        print(f"{style:<34} {turnover:>14.0f} {_pct(drag):>12}")

    print("\n  Breakeven: return needed just to match leaving it in cash at "
          f"{_pct(CASH_RATE, 1)}")
    for style, turnover in [("buy and hold", 0.0), ("monthly", 12.0), ("weekly", 52.0)]:
        drag = annual_cost_drag(turnover, per_round_trip)
        print(f"    {style:<22} {_pct(breakeven_return(drag, CASH_RATE))}")


def contributions_versus_returns() -> None:
    _rule("3. Contributions vs returns (7%/yr nominal, no trading costs)")
    for monthly in (1000.0, 2000.0):
        rows = project(monthly, annual_return=0.07, years=20)
        print(f"\n  {_gbp(monthly)}/month:")
        print(f"    {'year':>5} {'paid in':>12} {'balance':>12} {'growth':>12} {'growth %':>9}")
        for row in rows:
            if row.year in (1, 3, 5, 10, 15, 20):
                share = row.growth / row.balance if row.balance else 0.0
                print(
                    f"    {row.year:>5} {_gbp(row.total_contributed):>12} "
                    f"{_gbp(row.balance):>12} {_gbp(row.growth):>12} {_pct(share, 0):>9}"
                )
        print(
            "    -> Your own money is the larger half of the balance until "
            f"year {_crossover_year(rows)}."
        )


def _crossover_year(rows) -> int:
    """First year in which market growth exceeds money paid in."""
    for row in rows:
        if row.growth > row.total_contributed:
            return row.year
    return rows[-1].year


def isa_position() -> None:
    _rule("4. ISA capacity")
    print(f"  Allowance: {_gbp(ISA_ANNUAL_ALLOWANCE)} per tax year.")
    for monthly in (1000.0, 1666.0, 2000.0):
        annual = monthly * 12
        over = isa_overflow(monthly)
        verdict = (
            "fits entirely inside the ISA"
            if over == 0
            else f"{_gbp(over)}/yr spills into a taxable account"
        )
        print(f"  {_gbp(monthly)}/mo = {_gbp(annual)}/yr -> {verdict}")
    print(
        f"\n  {_gbp(ISA_ANNUAL_ALLOWANCE / 12)}/month is the largest contribution "
        "that stays fully sheltered.\n"
        "  Inside the ISA: no capital gains tax, no dividend tax, no reporting."
    )


def why_drawdowns_cost_money() -> None:
    _rule("5. Volatility drag: same average return, different outcome")
    print(f"{'strategy':<26} {'avg return':>11} {'volatility':>11} {'compounds at':>13}")
    for name, mu, sigma in [
        ("broad index", 0.07, 0.16),
        ("concentrated bets", 0.07, 0.35),
        ("leveraged / crypto", 0.07, 0.70),
    ]:
        g = volatility_drag(mu, sigma)
        print(f"{name:<26} {_pct(mu, 1):>11} {_pct(sigma, 0):>11} {_pct(g, 2):>13}")
    print(
        "\n  Identical average return. The volatile version compounds to less because\n"
        "  losses need larger gains to undo: -40% then +50% is not break-even, it is -10%."
    )


def main() -> None:
    print("=" * 74)
    print("Trading 212 -- GBP account, UK resident".center(74))
    print("=" * 74)

    costs = cost_of_one_round_trip()
    cost_of_turnover(costs[INSTRUMENTS[0].ticker])
    contributions_versus_returns()
    isa_position()
    why_drawdowns_cost_money()

    print("\n" + "=" * 74)
    print("Fees checked 2026-08. Verify in the app before acting on them.")
    print("Not financial advice.")
    print("=" * 74)


if __name__ == "__main__":
    main()
