"""Unit tests for file_manager.py. Uses temporary directories so the real
data/ folder is never touched."""

import os
import sys
import tempfile
import shutil
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import file_manager
from expense import Expense


class FileManagerTestCase(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.csv_path = os.path.join(self.tmpdir, "expenses.csv")

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)


class TestSaveAndLoad(FileManagerTestCase):
    def test_save_then_load_round_trip(self):
        expenses = [
            Expense(1500, "Food", "2026-12-01", "Grocery shopping"),
            Expense(2500, "Transport", "2026-12-02", "Cab rides"),
        ]
        file_manager.save_expenses(expenses, filename=self.csv_path)
        loaded, errors = file_manager.load_expenses(filename=self.csv_path)

        self.assertEqual(errors, [])
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0], expenses[0])
        self.assertEqual(loaded[1], expenses[1])

    def test_load_missing_file_returns_empty_list(self):
        loaded, errors = file_manager.load_expenses(
            filename=os.path.join(self.tmpdir, "does_not_exist.csv"))
        self.assertEqual(loaded, [])
        self.assertEqual(errors, [])

    def test_load_skips_bad_rows_and_reports_errors(self):
        with open(self.csv_path, "w", newline="") as f:
            f.write("Date,Category,Amount,Description\n")
            f.write("2026-12-01,Food,1500,Good row\n")
            f.write("2026-12-02,Transport,not_a_number,Bad amount\n")
            f.write("bad-date,Food,100,Bad date\n")

        loaded, errors = file_manager.load_expenses(filename=self.csv_path)
        self.assertEqual(len(loaded), 1)
        self.assertEqual(len(errors), 2)

    def test_append_expense_creates_file_with_header(self):
        e = Expense(100, "Food", "2026-12-01", "x")
        file_manager.append_expense(e, filename=self.csv_path)

        with open(self.csv_path) as f:
            content = f.read()
        self.assertIn("Date,Category,Amount,Description", content)
        self.assertIn("Food", content)

    def test_append_expense_does_not_duplicate_header(self):
        e1 = Expense(100, "Food", "2026-12-01", "a")
        e2 = Expense(200, "Transport", "2026-12-02", "b")
        file_manager.append_expense(e1, filename=self.csv_path)
        file_manager.append_expense(e2, filename=self.csv_path)

        loaded, errors = file_manager.load_expenses(filename=self.csv_path)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(errors, [])


class TestBackupRestore(FileManagerTestCase):
    def setUp(self):
        super().setUp()
        self.backup_dir = os.path.join(self.tmpdir, "backups")
        self._orig_backup_dir = file_manager.BACKUP_DIR
        file_manager.BACKUP_DIR = self.backup_dir

    def tearDown(self):
        file_manager.BACKUP_DIR = self._orig_backup_dir
        super().tearDown()

    def test_backup_data_creates_file(self):
        expenses = [Expense(100, "Food", "2026-12-01", "x")]
        file_manager.save_expenses(expenses, filename=self.csv_path)

        backup_path = file_manager.backup_data(filename=self.csv_path)
        self.assertIsNotNone(backup_path)
        self.assertTrue(os.path.exists(backup_path))

    def test_backup_with_no_data_file_returns_none(self):
        result = file_manager.backup_data(
            filename=os.path.join(self.tmpdir, "missing.csv"))
        self.assertIsNone(result)

    def test_restore_backup_overwrites_current_data(self):
        original = [Expense(100, "Food", "2026-12-01", "original")]
        file_manager.save_expenses(original, filename=self.csv_path)
        backup_path = file_manager.backup_data(filename=self.csv_path)
        backup_name = os.path.basename(backup_path)

        # Simulate new data added after the backup.
        changed = [Expense(999, "Shopping", "2026-12-03", "changed")]
        file_manager.save_expenses(changed, filename=self.csv_path)

        success = file_manager.restore_backup(backup_name, filename=self.csv_path)
        self.assertTrue(success)

        restored, _ = file_manager.load_expenses(filename=self.csv_path)
        self.assertEqual(restored, original)

    def test_restore_nonexistent_backup_fails(self):
        success = file_manager.restore_backup("nope.csv", filename=self.csv_path)
        self.assertFalse(success)

    def test_list_backups_returns_sorted_names(self):
        expenses = [Expense(100, "Food", "2026-12-01", "x")]
        file_manager.save_expenses(expenses, filename=self.csv_path)
        file_manager.backup_data(filename=self.csv_path)

        backups = file_manager.list_backups()
        self.assertEqual(len(backups), 1)
        self.assertTrue(backups[0].startswith("expenses_backup_"))


if __name__ == "__main__":
    unittest.main()
