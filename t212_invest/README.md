# t212_invest

Cost and contribution modelling for a Trading 212 account. No dependencies,
standard library only.

```bash
python3 -m t212_invest.report                       # numbers for a GBP/UK account
python3 -m unittest discover -s t212_invest/tests -t .
```

## Why this exists first

Before writing a trading strategy it is worth knowing what a strategy has to
beat. This package answers that:

- `costs.py` — what a trade actually costs on Trading 212: FX conversion,
  stamp duty and other transaction taxes, spread, deposit fees. The FX fee is
  charged on both legs and disappears entirely if the instrument trades in the
  account currency, which makes the choice of *listing line* worth more than
  most strategy decisions.
- `projection.py` — how contributions, returns, costs and volatility combine
  over time. Includes the ISA allowance and the breakeven return a strategy
  needs just to match leaving the money in interest-bearing cash.

## What the numbers say for a GBP account

| | |
|---|---|
| GBP-listed UCITS ETF, round trip | 0.10% (spread only) |
| Same fund via its USD line | 0.40% |
| Weekly signal strategy | 5.2% of the portfolio per year |
| Daily signal strategy | 25.2% per year |
| Breakeven for a weekly strategy | 9.5% return, just to match cash |

At £1,000–2,000/month, money paid in stays the larger half of the balance
until roughly year 19. Optimising the contribution rate and the tax wrapper
therefore moves the outcome more than optimising the strategy does, for a
long time.

## Assumptions

Fee schedule checked 2026-08 against published Trading 212 rates, ISA
allowance £20,000/tax year, cash interest 3.8% AER on GBP. These change —
`FeeSchedule.AS_OF` records when they were last verified. Re-check in the app
before acting on any number here.

Returns are nominal, inflation is not modelled, and the projections are
arithmetic, not forecasts. Not financial advice.
