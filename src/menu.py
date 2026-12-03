"""
menu.py
-------
The interactive command-line interface. Holds expenses in memory for the
session, persists to CSV via file_manager, and delegates calculations to
reports.py.
"""

from expense import Expense
import file_manager
import reports
import utils


class FinanceManagerApp:
    def __init__(self):
        self.expenses, load_errors = file_manager.load_expenses()
        if load_errors:
            print(f"⚠️  Loaded with {len(load_errors)} row(s) skipped due to bad data:")
            for err in load_errors[:5]:
                print(f"   - {err}")
            if len(load_errors) > 5:
                print(f"   ... and {len(load_errors) - 5} more.")
            utils.pause()

    # ------------------------------------------------------------------
    def run(self):
        while True:
            self._print_menu()
            choice = utils.prompt_choice("Enter your choice (1-7): ",
                                          [str(i) for i in range(1, 8)])
            if choice == "1":
                self.add_expense()
            elif choice == "2":
                self.view_all_expenses()
            elif choice == "3":
                self.view_category_summary()
            elif choice == "4":
                self.generate_monthly_report()
            elif choice == "5":
                self.search_expenses()
            elif choice == "6":
                self.backup_menu()
            elif choice == "7":
                print("\nThanks for using Personal Finance Manager. Goodbye! \U0001F44B")
                break

    def _print_menu(self):
        utils.print_header("PERSONAL FINANCE MANAGER")
        print("""
MAIN MENU:
1. Add New Expense
2. View All Expenses
3. View Category-wise Summary
4. Generate Monthly Report
5. Search Expenses
6. Backup / Restore Data
7. Exit
""")

    # ------------------------------------------------------------------
    # 1. Add
    # ------------------------------------------------------------------
    def add_expense(self):
        utils.print_header("ADD NEW EXPENSE")
        amount = utils.prompt_amount("Enter amount: ")
        if amount is None:
            print("Cancelled.")
            utils.pause()
            return

        category = utils.prompt_category()
        date = utils.prompt_date()
        description = utils.prompt_description()

        try:
            expense = Expense(amount, category, date, description)
        except ValueError as e:
            print(f"❌ Could not add expense: {e}")
            utils.pause()
            return

        self.expenses.append(expense)
        if file_manager.append_expense(expense):
            print("\n✅ Expense added successfully!")
        else:
            print("\n⚠️  Expense added in-session but could not be saved to disk.")

        utils.pause()

    # ------------------------------------------------------------------
    # 2. View all
    # ------------------------------------------------------------------
    def view_all_expenses(self):
        utils.print_header("ALL EXPENSES")
        if not self.expenses:
            print("No expenses recorded yet.")
        else:
            sorted_expenses = sorted(self.expenses, key=lambda e: e.date)
            for i, e in enumerate(sorted_expenses, start=1):
                print(f"{i:>3}. {e}")
            print("-" * 50)
            print(f"Total: {len(self.expenses)} expense(s), "
                  f"{utils.format_currency(reports.total_spent(self.expenses))}")
        utils.pause()

    # ------------------------------------------------------------------
    # 3. Category summary
    # ------------------------------------------------------------------
    def view_category_summary(self):
        utils.print_header("CATEGORY-WISE SUMMARY")
        reports.print_category_summary(self.expenses)
        utils.pause()

    # ------------------------------------------------------------------
    # 4. Monthly report
    # ------------------------------------------------------------------
    def generate_monthly_report(self):
        utils.print_header("GENERATE MONTHLY REPORT")
        while True:
            year_month = input("Enter month (YYYY-MM): ").strip()
            if utils.is_valid_month(year_month):
                break
            print("❌ Invalid format. Please use YYYY-MM (e.g. 2026-12).")

        reports.generate_monthly_report(self.expenses, year_month)
        utils.pause()

    # ------------------------------------------------------------------
    # 5. Search
    # ------------------------------------------------------------------
    def search_expenses(self):
        utils.print_header("SEARCH EXPENSES")
        print("Search by:")
        print("1. Category")
        print("2. Date (YYYY-MM-DD)")
        print("3. Description keyword")
        print("4. Amount range")
        choice = utils.prompt_choice("Choose search type (1-4): ", ["1", "2", "3", "4"])

        results = []
        if choice == "1":
            category = input("Enter category to search: ").strip().title()
            results = [e for e in self.expenses if e.category == category]
        elif choice == "2":
            date = input("Enter date (YYYY-MM-DD): ").strip()
            results = [e for e in self.expenses if e.date == date]
        elif choice == "3":
            keyword = input("Enter keyword: ").strip().lower()
            results = [e for e in self.expenses if keyword in e.description.lower()]
        elif choice == "4":
            min_amt = utils.prompt_amount("Enter minimum amount: ") or 0
            max_raw = input("Enter maximum amount (blank = no limit): ").strip()
            try:
                max_amt = float(max_raw) if max_raw else float("inf")
            except ValueError:
                print("❌ Invalid max amount, ignoring upper limit.")
                max_amt = float("inf")
            results = [e for e in self.expenses if min_amt <= e.amount <= max_amt]

        print()
        if not results:
            print("No matching expenses found.")
        else:
            for i, e in enumerate(sorted(results, key=lambda x: x.date), start=1):
                print(f"{i:>3}. {e}")
            print("-" * 50)
            print(f"Found {len(results)} expense(s), "
                  f"{utils.format_currency(reports.total_spent(results))}")

        utils.pause()

    # ------------------------------------------------------------------
    # 6. Backup / restore
    # ------------------------------------------------------------------
    def backup_menu(self):
        utils.print_header("BACKUP / RESTORE DATA")
        print("1. Create backup")
        print("2. Restore from backup")
        choice = utils.prompt_choice("Choose an option (1-2): ", ["1", "2"])

        if choice == "1":
            path = file_manager.backup_data()
            if path:
                print(f"\n✅ Backup created: {path}")
        else:
            backups = file_manager.list_backups()
            if not backups:
                print("\nNo backups found yet.")
            else:
                print("\nAvailable backups:")
                for i, b in enumerate(backups, start=1):
                    print(f"{i:>3}. {b}")
                idx = utils.prompt_choice(
                    f"Choose a backup to restore (1-{len(backups)}): ",
                    [str(i) for i in range(1, len(backups) + 1)]
                )
                chosen = backups[int(idx) - 1]
                if utils.confirm(f"This will overwrite current data with '{chosen}'. Continue? (y/n): "):
                    if file_manager.restore_backup(chosen):
                        self.expenses, _ = file_manager.load_expenses()
                        print("\n✅ Data restored successfully!")
                else:
                    print("Restore cancelled.")

        utils.pause()
