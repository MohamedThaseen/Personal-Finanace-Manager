"""
expense.py
----------
Defines the Expense class, the core data object for the Personal Finance Manager.
"""

from datetime import datetime


class Expense:
    """Represents a single expense entry."""

    #: Categories offered to the user; "Other" is always a safe fallback.
    VALID_CATEGORIES = ["Food", "Transport", "Entertainment", "Shopping",
                         "Bills", "Health", "Education", "Other"]

    def __init__(self, amount, category, date, description):
        """
        Create an Expense.

        Raises:
            ValueError: if amount, category, or date are invalid.
        """
        self.amount = self._validate_amount(amount)
        self.category = self._validate_category(category)
        self.date = self._validate_date(date)
        self.description = description.strip() if description else "N/A"

    # ------------------------------------------------------------------
    # Validation helpers (kept on the class so Expense is self-contained;
    # utils.py has user-input versions that call these during the CLI flow)
    # ------------------------------------------------------------------
    @staticmethod
    def _validate_amount(amount):
        try:
            value = float(amount)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid amount: {amount!r}. Amount must be a number.")
        if value <= 0:
            raise ValueError("Amount must be greater than zero.")
        return round(value, 2)

    @classmethod
    def _validate_category(cls, category):
        if not category or not str(category).strip():
            raise ValueError("Category cannot be empty.")
        category = str(category).strip().title()
        return category

    @staticmethod
    def _validate_date(date_str):
        if not date_str or not str(date_str).strip():
            raise ValueError("Date cannot be empty.")
        date_str = str(date_str).strip()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"Invalid date: {date_str!r}. Use YYYY-MM-DD format.")
        return date_str

    # ------------------------------------------------------------------
    # Conversion helpers used by file_manager.py
    # ------------------------------------------------------------------
    def to_dict(self):
        """Return a plain dict representation (used for CSV rows)."""
        return {
            "Date": self.date,
            "Category": self.category,
            "Amount": f"{self.amount:.2f}",
            "Description": self.description,
        }

    @classmethod
    def from_dict(cls, row):
        """Build an Expense from a CSV row dict. Raises ValueError on bad data."""
        return cls(
            amount=row["Amount"],
            category=row["Category"],
            date=row["Date"],
            description=row.get("Description", ""),
        )

    # ------------------------------------------------------------------
    # Dunder methods
    # ------------------------------------------------------------------
    def __str__(self):
        return f"{self.date} | {self.category:<13} | ₹{self.amount:>10,.2f} | {self.description}"

    def __repr__(self):
        return (f"Expense(amount={self.amount}, category={self.category!r}, "
                f"date={self.date!r}, description={self.description!r})")

    def __eq__(self, other):
        if not isinstance(other, Expense):
            return NotImplemented
        return (self.amount, self.category, self.date, self.description) == \
               (other.amount, other.category, other.date, other.description)
