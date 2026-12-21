"""Store expenses in a local SQLite database."""
import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation


def amount_in_cents(value):
    """Convert a positive decimal amount with at most two decimals to cents."""
    try:
        amount = Decimal(str(value))
        if not amount.is_finite() or amount <= 0 or amount > Decimal('100000000'):
            raise ValueError('Amount must be positive and at most 100000000.')
        if amount != amount.quantize(Decimal('0.01')):
            raise ValueError('Use at most two decimal places.')
        return int(amount * 100)
    except InvalidOperation as exc:
        raise ValueError('Enter a valid decimal amount.') from exc


def connect(path):
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute('''CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        spent_on TEXT NOT NULL,
        category TEXT NOT NULL,
        cents INTEGER NOT NULL,
        note TEXT NOT NULL
    )''')
    return connection


def add_expense(connection, amount, category, spent_on, note=''):
    cents = amount_in_cents(amount)
    day = date.fromisoformat(spent_on).isoformat()
    category = category.strip()
    if not category:
        raise ValueError('Category cannot be empty.')
    with connection:
        cursor = connection.execute(
            'INSERT INTO expenses (spent_on, category, cents, note) VALUES (?, ?, ?, ?)',
            (day, category, cents, note.strip()),
        )
    return cursor.lastrowid


def list_expenses(connection, month=None):
    if month is not None:
        date.fromisoformat(month + '-01')
        return connection.execute(
            'SELECT * FROM expenses WHERE substr(spent_on, 1, 7) = ? ORDER BY spent_on DESC, id DESC',
            (month,),
        ).fetchall()
    return connection.execute('SELECT * FROM expenses ORDER BY spent_on DESC, id DESC').fetchall()


def category_totals(connection, month=None):
    totals = {}
    for expense in list_expenses(connection, month):
        category = expense['category']
        totals[category] = totals.get(category, 0) + expense['cents']
    return sorted(totals.items(), key=lambda item: (-item[1], item[0]))


def delete_expense(connection, expense_id):
    with connection:
        cursor = connection.execute('DELETE FROM expenses WHERE id = ?', (expense_id,))
    return cursor.rowcount > 0


"""Run with python -m expense_tracker."""
import argparse
from contextlib import closing
from datetime import date



def money(cents):
    return f'{cents // 100}.{cents % 100:02d}'


def main():
    parser = argparse.ArgumentParser(description='Track personal expenses locally.')
    parser.add_argument('--db', default='expenses.db', help='SQLite file path')
    commands = parser.add_subparsers(dest='command', required=True)
    add = commands.add_parser('add', help='Add an expense')
    add.add_argument('amount')
    add.add_argument('category')
    add.add_argument('--date', default=date.today().isoformat(), dest='spent_on')
    add.add_argument('--note', default='')
    for name in ('list', 'summary'):
        command = commands.add_parser(name)
        command.add_argument('--month', help='Filter by YYYY-MM')
    delete = commands.add_parser('delete', help='Delete an expense by ID')
    delete.add_argument('id', type=int)
    args = parser.parse_args()
    try:
        with closing(connect(args.db)) as connection:
            if args.command == 'add':
                print(f'Added expense #{add_expense(connection, args.amount, args.category, args.spent_on, args.note)}')
            elif args.command == 'list':
                rows = list_expenses(connection, args.month)
                if not rows:
                    print('No expenses found.')
                for row in rows:
                    print(f"#{row['id']}  {row['spent_on']}  {row['category']}  {money(row['cents'])}  {row['note']}")
            elif args.command == 'summary':
                totals = category_totals(connection, args.month)
                for category, cents in totals:
                    print(f'{category}: {money(cents)}')
                print(f'Total: {money(sum(cents for _, cents in totals))}')
            elif args.command == 'delete':
                print('Deleted.' if delete_expense(connection, args.id) else 'Expense not found.')
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
