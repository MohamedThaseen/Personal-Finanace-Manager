"""Unit tests for expense.py."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from expense import Expense


class TestExpenseCreation(unittest.TestCase):
    def test_valid_expense(self):
        e = Expense(1500, "Food", "2026-12-01", "Grocery shopping")
        self.assertEqual(e.amount, 1500.0)
        self.assertEqual(e.category, "Food")
        self.assertEqual(e.date, "2026-12-01")
        self.assertEqual(e.description, "Grocery shopping")

    def test_amount_is_rounded_to_two_decimals(self):
        e = Expense(199.996, "Food", "2026-12-01", "x")
        self.assertEqual(e.amount, 200.0)

    def test_string_amount_is_coerced_to_float(self):
        e = Expense("1500", "Food", "2026-12-01", "x")
        self.assertEqual(e.amount, 1500.0)

    def test_category_is_title_cased_and_stripped(self):
        e = Expense(100, "  food  ", "2026-12-01", "x")
        self.assertEqual(e.category, "Food")

    def test_blank_description_defaults_to_na(self):
        e = Expense(100, "Food", "2026-12-01", "")
        self.assertEqual(e.description, "N/A")

    def test_description_is_stripped(self):
        e = Expense(100, "Food", "2026-12-01", "  lunch  ")
        self.assertEqual(e.description, "lunch")


class TestExpenseValidation(unittest.TestCase):
    def test_non_numeric_amount_raises(self):
        with self.assertRaises(ValueError):
            Expense("abc", "Food", "2026-12-01", "x")

    def test_zero_amount_raises(self):
        with self.assertRaises(ValueError):
            Expense(0, "Food", "2026-12-01", "x")

    def test_negative_amount_raises(self):
        with self.assertRaises(ValueError):
            Expense(-50, "Food", "2026-12-01", "x")

    def test_empty_category_raises(self):
        with self.assertRaises(ValueError):
            Expense(100, "", "2026-12-01", "x")

    def test_whitespace_only_category_raises(self):
        with self.assertRaises(ValueError):
            Expense(100, "   ", "2026-12-01", "x")

    def test_empty_date_raises(self):
        with self.assertRaises(ValueError):
            Expense(100, "Food", "", "x")

    def test_malformed_date_raises(self):
        with self.assertRaises(ValueError):
            Expense(100, "Food", "01-12-2026", "x")

    def test_invalid_calendar_date_raises(self):
        with self.assertRaises(ValueError):
            Expense(100, "Food", "2026-02-30", "x")


class TestExpenseConversion(unittest.TestCase):
    def test_to_dict_round_trips_through_from_dict(self):
        original = Expense(1500, "Food", "2026-12-01", "Grocery shopping")
        row = original.to_dict()
        rebuilt = Expense.from_dict(row)
        self.assertEqual(original, rebuilt)

    def test_to_dict_keys(self):
        e = Expense(100, "Food", "2026-12-01", "x")
        row = e.to_dict()
        self.assertEqual(set(row.keys()), {"Date", "Category", "Amount", "Description"})

    def test_from_dict_missing_description_defaults(self):
        e = Expense.from_dict({"Amount": "100", "Category": "Food", "Date": "2026-12-01"})
        self.assertEqual(e.description, "N/A")

    def test_equality(self):
        a = Expense(100, "Food", "2026-12-01", "lunch")
        b = Expense(100, "Food", "2026-12-01", "lunch")
        c = Expense(100, "Food", "2026-12-02", "lunch")
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_str_contains_key_fields(self):
        e = Expense(1500, "Food", "2026-12-01", "Grocery shopping")
        text = str(e)
        self.assertIn("2026-12-01", text)
        self.assertIn("Food", text)
        self.assertIn("Grocery shopping", text)


if __name__ == "__main__":
    unittest.main()
