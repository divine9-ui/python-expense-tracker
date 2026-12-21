import unittest

from expense_tracker import (
    add_expense, amount_in_cents, category_totals, connect, delete_expense, list_expenses,
)


class ExpenseTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(':memory:')
        self.addCleanup(self.db.close)

    def test_money_uses_integer_cents(self):
        self.assertEqual(amount_in_cents('12.34'), 1234)
        for value in ('0', '-2', 'NaN', 'Infinity', '1.234', 'abc'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                amount_in_cents(value)

    def test_month_filter_and_totals(self):
        add_expense(self.db, '12.30', 'Food', '2026-01-02')
        add_expense(self.db, '2.70', 'Food', '2026-01-03')
        add_expense(self.db, '8', 'Travel', '2026-02-01')
        self.assertEqual(len(list_expenses(self.db, '2026-01')), 2)
        self.assertEqual(category_totals(self.db), [('Food', 1500), ('Travel', 800)])

    def test_delete(self):
        expense_id = add_expense(self.db, '1', 'Food', '2026-01-01')
        self.assertTrue(delete_expense(self.db, expense_id))
        self.assertFalse(delete_expense(self.db, expense_id))

    def test_invalid_inputs_do_not_insert(self):
        for category, day in (('', '2026-01-01'), ('Food', '2026-02-30')):
            with self.assertRaises(ValueError):
                add_expense(self.db, '1', category, day)
        self.assertEqual(list_expenses(self.db), [])
        with self.assertRaises(ValueError):
            list_expenses(self.db, '2026-13')


if __name__ == '__main__':
    unittest.main()
