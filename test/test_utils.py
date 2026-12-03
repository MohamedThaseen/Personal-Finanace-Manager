"""Unit tests for utils.py. The interactive prompt_* functions are tested
by monkeypatching builtins.input."""

import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import utils


class TestFormatCurrency(unittest.TestCase):
    def test_formats_with_rupee_symbol_and_commas(self):
        self.assertEqual(utils.format_currency(1500), "₹1,500.00")

    def test_formats_zero(self):
        self.assertEqual(utils.format_currency(0), "₹0.00")

    def test_non_numeric_falls_back_to_zero(self):
        self.assertEqual(utils.format_currency("abc"), "₹0.00")


class TestIsValidMonth(unittest.TestCase):
    def test_valid_month(self):
        self.assertTrue(utils.is_valid_month("2026-12"))

    def test_invalid_month_format(self):
        self.assertFalse(utils.is_valid_month("12-2026"))

    def test_invalid_month_value(self):
        self.assertFalse(utils.is_valid_month("2026-13"))


class TestPromptAmount(unittest.TestCase):
    @patch("builtins.input", return_value="1500")
    def test_valid_amount(self, mock_input):
        self.assertEqual(utils.prompt_amount(), 1500.0)

    @patch("builtins.input", return_value="")
    def test_empty_input_returns_none(self, mock_input):
        self.assertIsNone(utils.prompt_amount())

    @patch("builtins.input", side_effect=["-5", "abc", "250"])
    def test_reprompts_until_valid(self, mock_input):
        self.assertEqual(utils.prompt_amount(), 250.0)


class TestPromptDate(unittest.TestCase):
    @patch("builtins.input", return_value="2026-12-01")
    def test_valid_date_passed_through(self, mock_input):
        self.assertEqual(utils.prompt_date(), "2026-12-01")

    @patch("builtins.input", side_effect=["not-a-date", "2026-12-01"])
    def test_reprompts_on_invalid_date(self, mock_input):
        self.assertEqual(utils.prompt_date(), "2026-12-01")


class TestPromptChoice(unittest.TestCase):
    @patch("builtins.input", side_effect=["9", "2"])
    def test_reprompts_until_valid_choice(self, mock_input):
        result = utils.prompt_choice("pick: ", ["1", "2", "3"])
        self.assertEqual(result, "2")


class TestConfirm(unittest.TestCase):
    @patch("builtins.input", return_value="y")
    def test_yes_variants(self, mock_input):
        self.assertTrue(utils.confirm())

    @patch("builtins.input", return_value="n")
    def test_no_variants(self, mock_input):
        self.assertFalse(utils.confirm())

    @patch("builtins.input", side_effect=["maybe", "yes"])
    def test_reprompts_on_garbage(self, mock_input):
        self.assertTrue(utils.confirm())


if __name__ == "__main__":
    unittest.main()
