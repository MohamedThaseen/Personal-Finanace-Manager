#!/usr/bin/env python3
"""
main.py
-------
Entry point for the Personal Finance Manager CLI.

Run with:  python main.py
"""

from menu import FinanceManagerApp


def main():
    app = FinanceManagerApp()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted. Goodbye! \U0001F44B")
    except Exception as e:
        # Catch-all so the user gets a readable message instead of a raw traceback.
        print(f"\n❌ An unexpected error occurred: {e}")
        print("Your previously saved data is safe in data/expenses.csv.")


if __name__ == "__main__":
    main()
