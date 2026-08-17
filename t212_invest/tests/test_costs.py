import unittest

from t212_invest.costs import (
    FeeSchedule,
    Instrument,
    Venue,
    annual_cost_drag,
    deposit_cost,
    leg_cost,
    round_trip_cost,
)

GBP_ETF = Instrument("VUAG", "GBP", Venue.UCITS_ETF, half_spread=0.0)
USD_ETF = Instrument("VUAA", "USD", Venue.UCITS_ETF, half_spread=0.0)
UK_SHARE = Instrument("LLOY", "GBP", Venue.UK_SHARE, half_spread=0.0)


class TestFxFee(unittest.TestCase):
    def test_no_fx_fee_when_instrument_matches_account_currency(self):
        cost = leg_cost(10_000, GBP_ETF, "GBP", is_buy=True)
        self.assertEqual(cost.fx, 0.0)

    def test_fx_fee_charged_when_currencies_differ(self):
        cost = leg_cost(10_000, USD_ETF, "GBP", is_buy=True)
        self.assertAlmostEqual(cost.fx, 15.0)

    def test_fx_fee_charged_on_sells_too(self):
        cost = leg_cost(10_000, USD_ETF, "GBP", is_buy=False)
        self.assertAlmostEqual(cost.fx, 15.0)

    def test_currency_comparison_is_case_insensitive(self):
        cost = leg_cost(10_000, Instrument("X", "gbp"), "GBP", is_buy=True)
        self.assertEqual(cost.fx, 0.0)


class TestTransactionTax(unittest.TestCase):
    def test_stamp_duty_on_uk_share_purchase(self):
        cost = leg_cost(10_000, UK_SHARE, "GBP", is_buy=True)
        self.assertAlmostEqual(cost.transaction_tax, 50.0)

    def test_no_stamp_duty_on_sale(self):
        cost = leg_cost(10_000, UK_SHARE, "GBP", is_buy=False)
        self.assertEqual(cost.transaction_tax, 0.0)

    def test_ucits_etf_pays_no_transaction_tax(self):
        cost = leg_cost(10_000, GBP_ETF, "GBP", is_buy=True)
        self.assertEqual(cost.transaction_tax, 0.0)

    def test_every_venue_has_a_rate(self):
        fees = FeeSchedule()
        for venue in Venue:
            self.assertIn(venue, fees.transaction_tax)


class TestRoundTrip(unittest.TestCase):
    def test_gbp_line_round_trip_is_free_of_fees(self):
        self.assertAlmostEqual(round_trip_cost(10_000, GBP_ETF, "GBP"), 0.0)

    def test_usd_line_round_trip_pays_fx_twice(self):
        self.assertAlmostEqual(round_trip_cost(10_000, USD_ETF, "GBP"), 0.003)

    def test_spread_is_charged_on_both_legs(self):
        inst = Instrument("X", "GBP", Venue.UCITS_ETF, half_spread=0.001)
        self.assertAlmostEqual(round_trip_cost(10_000, inst, "GBP"), 0.002)

    def test_round_trip_rejects_zero_notional(self):
        with self.assertRaises(ValueError):
            round_trip_cost(0, GBP_ETF, "GBP")

    def test_leg_cost_rejects_negative_value(self):
        with self.assertRaises(ValueError):
            leg_cost(-1, GBP_ETF, "GBP", is_buy=True)


class TestDeposits(unittest.TestCase):
    def test_bank_transfer_is_free(self):
        self.assertEqual(deposit_cost(50_000, "bank_transfer"), 0.0)

    def test_card_deposit_free_within_allowance(self):
        self.assertEqual(deposit_cost(2_000, "card"), 0.0)

    def test_card_deposit_charged_on_excess_only(self):
        self.assertAlmostEqual(deposit_cost(3_000, "card"), 7.0)

    def test_allowance_is_cumulative(self):
        cost = deposit_cost(1_000, "card", cumulative_card_deposits=2_000)
        self.assertAlmostEqual(cost, 7.0)

    def test_partially_used_allowance(self):
        cost = deposit_cost(1_000, "card", cumulative_card_deposits=1_500)
        self.assertAlmostEqual(cost, 3.5)

    def test_unknown_method_rejected(self):
        with self.assertRaises(ValueError):
            deposit_cost(100, "carrier_pigeon")


class TestCostDrag(unittest.TestCase):
    def test_drag_is_linear_in_turnover(self):
        self.assertAlmostEqual(annual_cost_drag(52, 0.003), 0.156)

    def test_buy_and_hold_has_no_drag(self):
        self.assertEqual(annual_cost_drag(0, 0.003), 0.0)

    def test_negative_turnover_rejected(self):
        with self.assertRaises(ValueError):
            annual_cost_drag(-1, 0.003)


if __name__ == "__main__":
    unittest.main()
