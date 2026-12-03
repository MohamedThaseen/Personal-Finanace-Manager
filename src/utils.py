"""
utils.py
--------
Shared validation, formatting, and small input-handling helpers used across
the CLI. Keeping these in one place avoids duplicating input-parsing logic
in menu.py and reports.py.
"""

from datetime import datetime

from expense import Expense


# ----------------------------------------------------------------------
# Formatting
# ----------------------------------------------------------------------
def format_currency(amount):
    """Format a number as Indian Rupees, e.g. 1500 -> '₹1,500.00'."""
    try:
        return f"₹{float(amount):,.2f}"
    except (TypeError, ValueError):
        return "₹0.00"


def print_header(title):
    width = 50
    print("=" * width)
    print(title.center(width))
    print("=" * width)


def print_divider(char="-", width=50):
    print(char * width)


def pause():
    input("\nPress Enter to continue...")


# ----------------------------------------------------------------------
# Input validation (used interactively by menu.py)
# ----------------------------------------------------------------------
def prompt_amount(prompt="Enter amount: "):
    """Keep asking until a valid positive amount is entered. Empty input cancels (returns None)."""
    while True:
        raw = input(prompt).strip()
        if raw == "":
            return None
        try:
            value = float(raw)
            if value <= 0:
                print("❌ Amount must be greater than zero. Try again.")
                continue
            return round(value, 2)
        except ValueError:
            print("❌ Invalid number. Please enter a numeric amount (e.g. 1500 or 199.50).")


def prompt_category(prompt=None):
    """Ask for a category, showing the suggested list but allowing free text."""
    options = "/".join(Expense.VALID_CATEGORIES)
    prompt = prompt or f"Enter category ({options}): "
    while True:
        raw = input(prompt).strip()
        if raw == "":
            print("❌ Category cannot be empty. Try again.")
            continue
        return raw.title()


def prompt_date(prompt="Enter date (YYYY-MM-DD): "):
    """Ask for a date in YYYY-MM-DD format. Empty input defaults to today."""
    while True:
        raw = input(prompt).strip()
        if raw == "":
            return datetime.today().strftime("%Y-%m-%d")
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            return raw
        except ValueError:
            print("❌ Invalid date format. Please use YYYY-MM-DD (e.g. 2026-12-03).")


def prompt_description(prompt="Enter description: "):
    raw = input(prompt).strip()
    return raw if raw else "N/A"


def prompt_choice(prompt, valid_choices):
    """Ask for a menu choice until it's one of valid_choices (strings)."""
    while True:
        raw = input(prompt).strip()
        if raw in valid_choices:
            return raw
        print(f"❌ Invalid choice. Please enter one of: {', '.join(valid_choices)}.")


def confirm(prompt="Are you sure? (y/n): "):
    while True:
        raw = input(prompt).strip().lower()
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False
        print("❌ Please answer y or n.")


def is_valid_month(month_str):
    """Check a YYYY-MM string."""
    try:
        datetime.strptime(month_str, "%Y-%m")
        return True
    except ValueError:
        return False
