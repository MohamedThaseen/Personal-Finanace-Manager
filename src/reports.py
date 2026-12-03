"""
reports.py
----------
Calculations and report generation: totals, averages, category-wise
breakdowns, and monthly reports (printed to screen and saved to file).
"""

import os
from collections import defaultdict
from datetime import datetime

from utils import format_currency

REPORTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")


def _ensure_reports_dir():
    os.makedirs(REPORTS_DIR, exist_ok=True)


# ----------------------------------------------------------------------
# Core calculations
# ----------------------------------------------------------------------
def total_spent(expenses):
    return round(sum(e.amount for e in expenses), 2)


def average_spent(expenses):
    if not expenses:
        return 0.0
    return round(total_spent(expenses) / len(expenses), 2)


def category_breakdown(expenses):
    """Return {category: total_amount}, sorted by amount descending."""
    totals = defaultdict(float)
    for e in expenses:
        totals[e.category] += e.amount
    return dict(sorted(totals.items(), key=lambda kv: kv[1], reverse=True))


def expenses_for_month(expenses, year_month):
    """Filter expenses whose date starts with 'YYYY-MM'."""
    return [e for e in expenses if e.date.startswith(year_month)]


def highest_expense(expenses):
    return max(expenses, key=lambda e: e.amount) if expenses else None


def lowest_expense(expenses):
    return min(expenses, key=lambda e: e.amount) if expenses else None


# ----------------------------------------------------------------------
# Display helpers
# ----------------------------------------------------------------------
def print_category_summary(expenses):
    if not expenses:
        print("No expenses recorded yet.")
        return

    breakdown = category_breakdown(expenses)
    total = total_spent(expenses)

    print("\nCATEGORY-WISE SUMMARY:")
    print("-" * 50)
    for category, amount in breakdown.items():
        pct = (amount / total * 100) if total else 0
        bar = "#" * int(pct // 4)
        print(f"{category:<15} {format_currency(amount):>14}  ({pct:5.1f}%) {bar}")
    print("-" * 50)
    print(f"{'TOTAL':<15} {format_currency(total):>14}")


def build_monthly_report_text(expenses, year_month):
    """Return the full monthly report as a printable/saveable string."""
    month_expenses = expenses_for_month(expenses, year_month)
    lines = []
    lines.append("=" * 50)
    lines.append(f"MONTHLY REPORT: {year_month}".center(50))
    lines.append("=" * 50)

    if not month_expenses:
        lines.append(f"No expenses found for {year_month}.")
        return "\n".join(lines)

    lines.append(f"Total expenses recorded : {len(month_expenses)}")
    lines.append(f"Total amount spent       : {format_currency(total_spent(month_expenses))}")
    lines.append(f"Average per expense      : {format_currency(average_spent(month_expenses))}")

    high = highest_expense(month_expenses)
    low = lowest_expense(month_expenses)
    lines.append(f"Highest expense          : {format_currency(high.amount)} ({high.category} - {high.description})")
    lines.append(f"Lowest expense           : {format_currency(low.amount)} ({low.category} - {low.description})")

    lines.append("")
    lines.append("Category breakdown:")
    lines.append("-" * 50)
    breakdown = category_breakdown(month_expenses)
    month_total = total_spent(month_expenses)
    for category, amount in breakdown.items():
        pct = (amount / month_total * 100) if month_total else 0
        lines.append(f"  {category:<15} {format_currency(amount):>14}  ({pct:5.1f}%)")

    lines.append("")
    lines.append("All transactions this month:")
    lines.append("-" * 50)
    for e in sorted(month_expenses, key=lambda x: x.date):
        lines.append(str(e))

    return "\n".join(lines)


def generate_monthly_report(expenses, year_month, save_to_file=True):
    """Print the monthly report, and optionally save it to reports/."""
    report_text = build_monthly_report_text(expenses, year_month)
    print()
    print(report_text)

    if save_to_file:
        _ensure_reports_dir()
        filename = os.path.join(REPORTS_DIR, f"report_{year_month}.txt")
        try:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(report_text)
                f.write(f"\n\nGenerated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            print(f"\n\U0001F4C4 Report saved to: {filename}")
        except OSError as e:
            print(f"❌ Could not save report file: {e}")
