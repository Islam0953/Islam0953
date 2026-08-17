"""Where the money actually comes from: contributions, costs, and time.

The point of this module is to make the relative size of the levers visible.
For an account being funded at a meaningful rate, the contribution term
dominates the return term for years -- which reorders what is worth
optimising.

All returns here are *nominal*. Inflation is not modelled; compare outcomes
against each other, not against today's prices.
"""

from __future__ import annotations

from dataclasses import dataclass

#: UK Stocks & Shares ISA subscription limit per tax year.
ISA_ANNUAL_ALLOWANCE = 20_000.0


def monthly_rate(annual_return: float) -> float:
    """Monthly rate that compounds to `annual_return` over 12 months.

    Deliberately geometric rather than annual/12: the naive version silently
    overstates growth, and the error compounds over a long projection.
    """
    if annual_return <= -1.0:
        raise ValueError("annual return must be greater than -100%")
    return (1.0 + annual_return) ** (1.0 / 12.0) - 1.0


@dataclass(frozen=True)
class YearRow:
    year: int
    contributed_this_year: float
    total_contributed: float
    balance: float

    @property
    def growth(self) -> float:
        """Everything in the balance that did not come from the user's pocket."""
        return self.balance - self.total_contributed


def project(
    monthly_contribution: float,
    annual_return: float,
    years: int,
    starting_balance: float = 0.0,
    annual_cost_drag: float = 0.0,
) -> list[YearRow]:
    """Grow a balance month by month, charging costs once a year.

    Costs are charged annually on the closing balance rather than per trade:
    this module answers "how much does turnover cost me", and the per-trade
    detail lives in costs.py.
    """
    if years < 0:
        raise ValueError("years must be non-negative")
    if monthly_contribution < 0:
        raise ValueError("contribution must be non-negative")
    if not 0.0 <= annual_cost_drag < 1.0:
        raise ValueError("cost drag must be a fraction in [0, 1)")

    r = monthly_rate(annual_return)
    balance = starting_balance
    contributed = starting_balance
    rows: list[YearRow] = []

    for year in range(1, years + 1):
        for _ in range(12):
            # Contribute at month end, so the first month earns nothing on it.
            balance = balance * (1.0 + r) + monthly_contribution
            contributed += monthly_contribution
        balance *= 1.0 - annual_cost_drag
        rows.append(
            YearRow(
                year=year,
                contributed_this_year=monthly_contribution * 12,
                total_contributed=contributed,
                balance=balance,
            )
        )

    return rows


def volatility_drag(arithmetic_return: float, volatility: float) -> float:
    """Compound (geometric) return implied by an average return and its vol.

    Uses the standard g ~= mu - sigma^2/2 approximation. This is why halving
    drawdowns raises the final balance even when it does not raise the average
    return: the money compounds, and compounding punishes variance.
    """
    if volatility < 0:
        raise ValueError("volatility must be non-negative")
    return arithmetic_return - (volatility**2) / 2.0


def isa_overflow(monthly_contribution: float) -> float:
    """Annual contribution that will not fit in the ISA allowance.

    Anything above this has to sit in a taxable account, where gains and
    dividends are taxed -- a permanent haircut no strategy recovers.
    """
    return max(0.0, monthly_contribution * 12 - ISA_ANNUAL_ALLOWANCE)


def breakeven_return(annual_cost_drag: float, cash_rate: float) -> float:
    """Return a strategy must earn just to match leaving the money in cash.

    The honest benchmark is not zero. Uninvested cash earns interest, so a
    strategy has to clear both that and its own trading costs before it has
    produced anything at all.
    """
    if annual_cost_drag >= 1.0:
        raise ValueError("cost drag must be below 100%")
    return (1.0 + cash_rate) / (1.0 - annual_cost_drag) - 1.0
