# Python Expense Tracker

A local command-line app for recording expenses and reviewing spending by category. Built with Python and SQLite using only the standard library.

## Features

- Add dated expenses with a category and optional note.
- List expenses and summarize totals by month.
- Delete an expense by ID.
- Store money as integer cents to avoid floating-point rounding errors.

## Run locally

Install Python 3.10 or newer, then open a terminal in this folder.

```sh
python -m expense_tracker add 12.50 Food --date 2026-01-05 --note "Lunch"
python -m expense_tracker add 8.25 Travel --date 2026-01-06
python -m expense_tracker list --month 2026-01
python -m expense_tracker summary --month 2026-01
python -m expense_tracker delete 1
```

On Windows, use `py` if `python` is unavailable. The app creates `expenses.db` in the current folder. Use `--db path/to/file.db` before the command to choose a different database.

## Tests

```sh
python -m unittest discover -v
```

## How it works

- `expense_tracker.py` parses commands and prints results.
- `expense_tracker.py` validates values and reads and writes SQLite records.
- `test_expenses.py` uses an in-memory database to test behavior.

The app assumes one currency per database. It does not convert currencies or sync between devices.

## Practice explaining it

Why store cents as integers? Decimal amounts such as 0.10 can be awkward in binary floating point. Converting validated amounts to cents makes addition exact for two-decimal currencies.

Try adding a command that shows one expense by ID. Start with a storage function, write a test, then connect it to the command-line parser.
