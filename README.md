# Personal Finance Manager

A command-line personal finance tracker built with Python, using an
object-oriented design and CSV-based persistence.

## Run it

```
python main.py
```

## Structure

- `main.py` — entry point
- `expense.py` — the `Expense` class (validation, formatting)
- `file_manager.py` — CSV load/save/append, backup & restore
- `reports.py` — totals, averages, category breakdowns, monthly reports
- `menu.py` — the interactive CLI menu
- `utils.py` — shared input validation & formatting helpers
- `data/expenses.csv` — where your expenses are stored
- `data/backups/` — timestamped backups (created on demand)
- `reports/` — saved monthly report text files

## Features

1. Add new expenses (amount, category, date, description) with full input validation
2. View all expenses, sorted by date
3. Category-wise summary with percentage breakdown
4. Monthly report (total, average, highest/lowest, category breakdown) — printed and saved to `reports/`
5. Search by category, date, description keyword, or amount range
6. Backup data to `data/backups/`, and restore from any previous backup
