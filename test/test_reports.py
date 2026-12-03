"""Unit tests for reports.py."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import reports
from expense import Expense


def make_expenses():
    return [
        Expense(1000, "Food", "2026-12-01", "Groceries"),
        Expense(500, "Food", "2026-12-15", "Snacks"),
        Expense(2000, "Transport", "2026-12-02", "Cab"),
        Expense(300, "Entertainment", "2026-11-20", "Movie"),
    ]


class TestCalculations(unittest.TestCase):
    def test_total_spent(self):
        self.assertEqual(reports.total_spent(make_expenses()), 3800)

    def test_total_spent_empty_list(self):
        self.assertEqual(reports.total_spent([]), 0)

    def test_average_spent(self):
        self.assertEqual(reports.average_spent(make_expenses()), 950.0)

    def test_average_spent_empty_list_is_zero(self):
        self.assertEqual(reports.average_spent([]), 0.0)

    def test_category_breakdown_totals(self):
        breakdown = reports.category_breakdown(make_expenses())
        self.assertEqual(breakdown["Food"], 1500)
        self.assertEqual(breakdown["Transport"], 2000)
        self.assertEqual(breakdown["Entertainment"], 300)

    def test_category_breakdown_sorted_descending(self):
        breakdown = reports.category_breakdown(make_expenses())
        amounts = list(breakdown.values())
        self.assertEqual(amounts, sorted(amounts, reverse=True))

    def test_expenses_for_month_filters_correctly(self):
        december = reports.expenses_for_month(make_expenses(), "2026-12")
        self.assertEqual(len(december), 3)
        november = reports.expenses_for_month(make_expenses(), "2026-11")
        self.assertEqual(len(november), 1)

    def test_highest_and_lowest_expense(self):
        expenses = make_expenses()
        self.assertEqual(reports.highest_expense(expenses).amount, 2000)
        self.assertEqual(reports.lowest_expense(expenses).amount, 300)

    def test_highest_lowest_empty_list_is_none(self):
        self.assertIsNone(reports.highest_expense([]))
        self.assertIsNone(reports.lowest_expense([]))


class TestMonthlyReportText(unittest.TestCase):
    def test_report_includes_total_and_category_lines(self):
        text = reports.build_monthly_report_text(make_expenses(), "2026-12")
        self.assertIn("2026-12", text)
        self.assertIn("Total amount spent", text)
        self.assertIn("Food", text)
        self.assertIn("Transport", text)

    def test_report_for_month_with_no_expenses(self):
        text = reports.build_monthly_report_text(make_expenses(), "2099-01")
        self.assertIn("No expenses found", text)


if __name__ == "__main__":
    unittest.main()
