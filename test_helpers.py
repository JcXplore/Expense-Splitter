"""Run with: python -m unittest test_helpers.py"""

import unittest

from helpers import compute_balances, settle_up, split_equal, to_cents


class TestHelpers(unittest.TestCase):
    def test_to_cents(self):
        self.assertEqual(to_cents("900"), 90000)
        self.assertEqual(to_cents(" 12.5 "), 1250)
        for bad in ["", "abc", "0", "-5", "1.234", "nan", "inf"]:
            self.assertIsNone(to_cents(bad), bad)

    def test_even_split(self):
        self.assertEqual(split_equal(90000, 3), [30000, 30000, 30000])

    def test_split_with_leftover_cents(self):
        shares = split_equal(100, 3)
        self.assertEqual(shares, [34, 33, 33])
        self.assertEqual(sum(shares), 100)

    def test_balances_net_to_zero(self):
        # Ana pays 900 split 3 ways; Ben pays 100 split with Cara
        paid = [(1, 90000), (2, 10000)]
        owed = [(1, 30000), (2, 30000), (3, 30000), (2, 5000), (3, 5000)]
        balances = compute_balances([1, 2, 3], paid, owed)
        self.assertEqual(balances, {1: 60000, 2: -25000, 3: -35000})
        self.assertEqual(sum(balances.values()), 0)

    def test_settle_simple_case(self):
        payments = settle_up({1: 60000, 2: -30000, 3: -30000})
        self.assertCountEqual(payments, [(2, 1, 30000), (3, 1, 30000)])

    def test_settle_clears_everyone(self):
        balances = {1: 5000, 2: 2500, 3: -4000, 4: -3500}
        for debtor, creditor, cents in settle_up(balances):
            balances[debtor] += cents
            balances[creditor] -= cents
        self.assertTrue(all(b == 0 for b in balances.values()))

    def test_settled_group_needs_no_payments(self):
        self.assertEqual(settle_up({1: 0, 2: 0}), [])


if __name__ == "__main__":
    unittest.main()
