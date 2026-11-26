# Expense Splitter

Video demo: <URL HERE>

<!-- Draft outline. Rewrite each section in your own words (aim for ~750 words). -->

## Description

A small Flask web app where a group (a trip, a household, a study group) records shared
expenses. It tracks who paid and who owes whom, and suggests the payments needed to settle up.
Each group gets its own link instead of a login.

## How to run

```
pip install -r requirements.txt
flask run
```

`expenses.db` is created from `schema.sql` the first time the app starts.
Run the tests with `python -m unittest test_helpers.py`.

## Files

- `app.py`: Flask routes: create a group, show a group, add an expense, mark a payment as done.
- `helpers.py`: pure money functions (parse amounts, equal split, balances, greedy settle-up). No database calls, so they are easy to test.
- `test_helpers.py`: unit tests for `helpers.py`.
- `schema.sql`: table definitions (groups, members, expenses, shares, settlements).
- `templates/`: `layout.html`, `index.html` (create a group), `group.html` (balances, settle up, expenses), `add.html` (add an expense).
- `static/styles.css`: styling.

## Design choices

- **Cents, not floats.** Amounts are stored as whole integer cents. Floats can't represent
  values like 0.10 exactly, so sums drift. Input is parsed with `Decimal` and rejected if it has
  more than two decimal places.
- **Leftover cents.** ₱100.00 split three ways gives 3,334 + 3,333 + 3,333 cents, so shares
  always add up to the exact total.
- **Balances.** `balance = total paid − total share`. A payment marked as done counts as
  "paid" for the sender and "share" for the receiver, so it moves both toward zero.
- **Greedy settle-up.** The biggest debtor pays the biggest creditor, repeated until everyone is
  at zero. It needs at most (people − 1) payments but is not always the true minimum; finding
  the minimum is a much harder problem, and greedy is easy to explain.
- **Shareable links instead of login.** Each group has a random code in its URL. Anyone with
  the link can view and edit the group, which removes accounts and passwords entirely.

## Limitations

- Anyone with the link can change the group.
- Members can only be added when the group is created.
- Only equal splits; expenses can't be edited or deleted yet.

## What I'd add next

Unequal splits, editing and deleting expenses, CSV export.
