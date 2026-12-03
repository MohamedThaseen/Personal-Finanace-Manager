"""
file_manager.py
----------------
All CSV persistence: loading/saving expenses and backup/restore.
Isolating file I/O here means the rest of the app never touches `open()`
or `csv` directly.
"""

import csv
import os
import shutil
from datetime import datetime

from expense import Expense

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DEFAULT_FILE = os.path.join(DATA_DIR, "expenses.csv")
BACKUP_DIR = os.path.join(DATA_DIR, "backups")

FIELDNAMES = ["Date", "Category", "Amount", "Description"]


def _ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(BACKUP_DIR, exist_ok=True)


def load_expenses(filename=DEFAULT_FILE):
    """
    Load expenses from a CSV file.

    Returns:
        (expenses, errors) -- expenses is a list[Expense]; errors is a list
        of human-readable strings describing any rows that were skipped.
    """
    _ensure_dirs()
    expenses = []
    errors = []

    if not os.path.exists(filename):
        return expenses, errors

    try:
        with open(filename, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for line_num, row in enumerate(reader, start=2):  # header is line 1
                try:
                    expenses.append(Expense.from_dict(row))
                except (ValueError, KeyError) as e:
                    errors.append(f"Line {line_num}: skipped ({e})")
    except (OSError, csv.Error) as e:
        errors.append(f"Could not read {filename}: {e}")

    return expenses, errors


def save_expenses(expenses, filename=DEFAULT_FILE):
    """
    Save all expenses to a CSV file, overwriting it.

    Returns:
        True on success, False on failure (and prints the reason).
    """
    _ensure_dirs()
    try:
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()
            for expense in expenses:
                writer.writerow(expense.to_dict())
        return True
    except OSError as e:
        print(f"❌ Could not save expenses: {e}")
        return False


def append_expense(expense, filename=DEFAULT_FILE):
    """
    Append a single expense to the CSV file without rewriting the whole
    thing. Writes the header first if the file is new/empty.
    """
    _ensure_dirs()
    file_exists = os.path.exists(filename) and os.path.getsize(filename) > 0
    try:
        with open(filename, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            if not file_exists:
                writer.writeheader()
            writer.writerow(expense.to_dict())
        return True
    except OSError as e:
        print(f"❌ Could not save expense: {e}")
        return False


def backup_data(filename=DEFAULT_FILE):
    """
    Copy the current expenses file into data/backups/ with a timestamped name.

    Returns:
        The backup file path on success, or None on failure.
    """
    _ensure_dirs()
    if not os.path.exists(filename):
        print("❌ No data file found to back up yet.")
        return None

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"expenses_backup_{timestamp}.csv"
    backup_path = os.path.join(BACKUP_DIR, backup_name)

    try:
        shutil.copy2(filename, backup_path)
        return backup_path
    except OSError as e:
        print(f"❌ Backup failed: {e}")
        return None


def list_backups():
    """Return a sorted list of backup filenames (most recent last)."""
    _ensure_dirs()
    if not os.path.isdir(BACKUP_DIR):
        return []
    files = [f for f in os.listdir(BACKUP_DIR) if f.endswith(".csv")]
    return sorted(files)


def restore_backup(backup_filename, filename=DEFAULT_FILE):
    """
    Restore expenses.csv from a chosen backup file in data/backups/.

    Returns:
        True on success, False on failure.
    """
    _ensure_dirs()
    backup_path = os.path.join(BACKUP_DIR, backup_filename)
    if not os.path.exists(backup_path):
        print(f"❌ Backup file not found: {backup_filename}")
        return False

    try:
        # Keep a safety copy of current data before overwriting it.
        if os.path.exists(filename):
            shutil.copy2(filename, filename + ".pre_restore")
        shutil.copy2(backup_path, filename)
        return True
    except OSError as e:
        print(f"❌ Restore failed: {e}")
        return False
