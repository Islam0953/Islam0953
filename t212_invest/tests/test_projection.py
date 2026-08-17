import unittest

from t212_invest.projection import (
    ISA_ANNUAL_ALLOWANCE,
    breakeven_return,
    isa_overflow,
    monthly_rate,
    project,
    volatility_drag,
)


class TestMonthlyRate(unittest.TestCase):
    def test_compounds_back_to_the_annual_rate(self):
        r = monthly_rate(0.07)
        self.assertAlmostEqual((1 + r) ** 12 - 1, 0.07)

    def test_is_smaller_than_the_naive_twelfth(self):
        # The naive annual/12 overstates growth; guard against regressing to it.
        self.assertLess(monthly_rate(0.07), 0.07 / 12)

    def test_zero_return_gives_zero_rate(self):
        self.assertAlmostEqual(monthly_rate(0.0), 0.0)

    def test_total_loss_rejected(self):
        with self.assertRaises(ValueError):
            monthly_rate(-1.0)


class TestProject(unittest.TestCase):
    def test_zero_return_balance_equals_contributions(self):
        rows = project(1_000, annual_return=0.0, years=3)
        self.assertAlmostEqual(rows[-1].balance, 36_000)
        self.assertAlmostEqual(rows[-1].growth, 0.0)

    def test_contributions_accumulate_linearly(self):
        rows = project(1_000, annual_return=0.07, years=5)
        self.assertAlmostEqual(rows[-1].total_contributed, 60_000)

    def test_growth_is_balance_minus_contributions(self):
        rows = project(1_500, annual_return=0.07, years=10)
        row = rows[-1]
        self.assertAlmostEqual(row.growth, row.balance - row.total_contributed)

    def test_positive_return_beats_zero_return(self):
        with_growth = project(1_000, 0.07, 10)[-1].balance
        without = project(1_000, 0.0, 10)[-1].balance
        self.assertGreater(with_growth, without)

    def test_starting_balance_counts_as_contributed(self):
        rows = project(0, annual_return=0.0, years=1, starting_balance=5_000)
        self.assertAlmostEqual(rows[-1].total_contributed, 5_000)
        self.assertAlmostEqual(rows[-1].growth, 0.0)

    def test_cost_drag_reduces_the_balance(self):
        clean = project(1_000, 0.07, 10)[-1].balance
        dragged = project(1_000, 0.07, 10, annual_cost_drag=0.02)[-1].balance
        self.assertLess(dragged, clean)

    def test_contributions_dominate_early(self):
        # The whole argument of this project: at year 5 the user's own money
        # is still the large majority of the balance.
        row = project(1_500, 0.07, 5)[-1]
        self.assertGreater(row.total_contributed, row.growth * 3)

    def test_zero_years_gives_no_rows(self):
        self.assertEqual(project(1_000, 0.07, 0), [])

    def test_negative_years_rejected(self):
        with self.assertRaises(ValueError):
            project(1_000, 0.07, -1)

    def test_cost_drag_of_one_rejected(self):
        with self.assertRaises(ValueError):
            project(1_000, 0.07, 5, annual_cost_drag=1.0)


class TestVolatilityDrag(unittest.TestCase):
    def test_no_volatility_means_no_drag(self):
        self.assertAlmostEqual(volatility_drag(0.07, 0.0), 0.07)

    def test_higher_volatility_compounds_to_less(self):
        self.assertLess(volatility_drag(0.07, 0.35), volatility_drag(0.07, 0.16))

    def test_negative_volatility_rejected(self):
        with self.assertRaises(ValueError):
            volatility_drag(0.07, -0.1)


class TestIsa(unittest.TestCase):
    def test_contribution_within_allowance_does_not_overflow(self):
        self.assertEqual(isa_overflow(1_000), 0.0)

    def test_contribution_above_allowance_overflows(self):
        self.assertAlmostEqual(isa_overflow(2_000), 4_000)

    def test_allowance_boundary_is_exact(self):
        self.assertEqual(isa_overflow(ISA_ANNUAL_ALLOWANCE / 12), 0.0)


class TestBreakeven(unittest.TestCase):
    def test_with_no_costs_breakeven_is_the_cash_rate(self):
        self.assertAlmostEqual(breakeven_return(0.0, 0.038), 0.038)

    def test_costs_raise_the_bar(self):
        self.assertGreater(breakeven_return(0.156, 0.038), 0.038)

    def test_impossible_drag_rejected(self):
        with self.assertRaises(ValueError):
            breakeven_return(1.0, 0.038)


if __name__ == "__main__":
    unittest.main()
