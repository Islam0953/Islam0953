"""Cost model for a Trading 212 account.

Every number here is a published fee, not an estimate, except the spread —
which is a real cost but depends on the instrument and the moment, so it is
an explicit input rather than a constant.

Fee schedules change. `FeeSchedule.AS_OF` records when these were checked;
re-verify in the app before trusting a number that decides a trade.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Venue(Enum):
    """What transaction taxes apply, which depends on where the company or
    fund is incorporated -- not on where it is listed or traded."""

    #: Irish-domiciled UCITS ETFs (VUAG, VWRP, ...). No transaction tax.
    UCITS_ETF = "ucits_etf"
    #: Shares in UK-incorporated companies. 0.5% SDRT on purchase.
    UK_SHARE = "uk_share"
    #: Shares in Irish-incorporated companies. 1% stamp duty on purchase.
    IE_SHARE = "ie_share"
    #: Shares in large French companies. 0.3% FTT on purchase.
    FR_SHARE = "fr_share"
    #: Everything else (US, German, Dutch shares...). No transaction tax.
    OTHER = "other"


@dataclass(frozen=True)
class FeeSchedule:
    """Published Trading 212 fees and statutory transaction taxes."""

    AS_OF = "2026-08"

    #: Currency conversion, charged when instrument currency != account currency.
    #: Applies to both buys and sells.
    fx_rate: float = 0.0015
    #: Dealing commission and platform fee on Invest/ISA.
    commission: float = 0.0
    #: Statutory transaction tax on purchase, by venue. Buys only, never sells.
    transaction_tax: dict[Venue, float] = field(
        default_factory=lambda: {
            Venue.UCITS_ETF: 0.0,
            Venue.UK_SHARE: 0.005,
            Venue.IE_SHARE: 0.01,
            Venue.FR_SHARE: 0.003,
            Venue.OTHER: 0.0,
        }
    )
    #: Card / e-wallet deposits are free up to this cumulative amount...
    free_card_deposit_allowance: float = 2000.0
    #: ...and cost this fraction above it. Bank transfers are free throughout.
    card_deposit_rate: float = 0.007


@dataclass(frozen=True)
class Instrument:
    """What we need to know about an instrument to price a trade in it."""

    ticker: str
    #: Currency the instrument trades in, e.g. "GBP" for an LSE GBP line.
    currency: str
    venue: Venue = Venue.UCITS_ETF
    #: Half the bid-ask spread, as a fraction. This is what a market order
    #: gives up against mid on each leg. 0.0005 (5bp) is typical for a large
    #: liquid ETF; a small-cap share can be 50bp or worse.
    half_spread: float = 0.0005


@dataclass(frozen=True)
class TradeCost:
    """Itemised cost of one leg (a buy or a sell)."""

    fx: float
    transaction_tax: float
    commission: float
    spread: float

    @property
    def total(self) -> float:
        return self.fx + self.transaction_tax + self.commission + self.spread

    def as_dict(self) -> dict[str, float]:
        return {
            "fx": self.fx,
            "transaction_tax": self.transaction_tax,
            "commission": self.commission,
            "spread": self.spread,
            "total": self.total,
        }


def leg_cost(
    value: float,
    instrument: Instrument,
    account_currency: str,
    is_buy: bool,
    fees: FeeSchedule | None = None,
) -> TradeCost:
    """Cost of a single buy or sell of `value` (in account currency).

    The FX fee is the one most people miss: it is charged on *both* legs, so
    a round trip costs twice what the headline rate suggests. It disappears
    entirely when the instrument trades in the account currency -- which is a
    choice of listing line, not a choice of investment.
    """
    if value < 0:
        raise ValueError(f"trade value must be non-negative, got {value}")
    fees = fees or FeeSchedule()

    needs_conversion = instrument.currency.upper() != account_currency.upper()
    fx = value * fees.fx_rate if needs_conversion else 0.0

    tax = value * fees.transaction_tax[instrument.venue] if is_buy else 0.0

    return TradeCost(
        fx=fx,
        transaction_tax=tax,
        commission=value * fees.commission,
        spread=value * instrument.half_spread,
    )


def round_trip_cost(
    value: float,
    instrument: Instrument,
    account_currency: str,
    fees: FeeSchedule | None = None,
) -> float:
    """Cost of buying and later selling `value`, as a fraction of `value`.

    This is the number a strategy has to beat before it earns anything. We
    price both legs off the same notional, which slightly understates the sell
    leg if the position grew -- deliberately conservative in the strategy's
    favour, so a strategy that fails this test fails for real.
    """
    if value <= 0:
        raise ValueError(f"trade value must be positive, got {value}")
    buy = leg_cost(value, instrument, account_currency, is_buy=True, fees=fees)
    sell = leg_cost(value, instrument, account_currency, is_buy=False, fees=fees)
    return (buy.total + sell.total) / value


def deposit_cost(
    amount: float,
    method: str,
    cumulative_card_deposits: float = 0.0,
    fees: FeeSchedule | None = None,
) -> float:
    """Cost of funding the account.

    Bank transfer is free. Card and e-wallet deposits are free up to a
    lifetime cumulative allowance, then charged on the excess.
    """
    if amount < 0:
        raise ValueError(f"deposit amount must be non-negative, got {amount}")
    fees = fees or FeeSchedule()

    if method == "bank_transfer":
        return 0.0
    if method not in ("card", "ewallet"):
        raise ValueError(f"unknown deposit method: {method!r}")

    remaining_allowance = max(
        0.0, fees.free_card_deposit_allowance - cumulative_card_deposits
    )
    chargeable = max(0.0, amount - remaining_allowance)
    return chargeable * fees.card_deposit_rate


def annual_cost_drag(
    round_trips_per_year: float,
    cost_per_round_trip: float,
) -> float:
    """Fraction of the portfolio consumed per year by trading.

    `round_trips_per_year` is turnover: 1.0 means the whole portfolio is sold
    and rebought once a year. This is the arithmetic that kills most retail
    strategies -- it is linear in turnover and completely independent of
    whether the strategy is any good.
    """
    if round_trips_per_year < 0:
        raise ValueError("turnover must be non-negative")
    return round_trips_per_year * cost_per_round_trip
