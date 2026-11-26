"""Pure money logic: no database, no Flask. All amounts are integer cents."""

from decimal import Decimal, InvalidOperation


def to_cents(text):
    """Turn user input like "900" or "12.50" into cents (int), or None if invalid."""
    try:
        value = Decimal(text.strip())
    except (InvalidOperation, AttributeError):
        return None
    # Reject NaN/infinity, zero or negative amounts, and more than 2 decimal places
    if not value.is_finite() or value <= 0 or value != value.quantize(Decimal("0.01")):
        return None
    return int(value * 100)


def split_equal(amount_cents, count):
    """Split amount_cents into `count` shares that add up exactly.

    The leftover cents go to the first few people, e.g. 100 / 3 -> [34, 33, 33].
    """
    base, leftover = divmod(amount_cents, count)
    return [base + 1 if i < leftover else base for i in range(count)]


def compute_balances(member_ids, paid, owed):
    """Return {member_id: balance}. Positive = is owed money, negative = owes.

    paid: list of (member_id, cents) the member put in (expenses paid, settlements sent)
    owed: list of (member_id, cents) the member used up (shares, settlements received)
    """
    balances = {m: 0 for m in member_ids}
    for member, cents in paid:
        balances[member] += cents
    for member, cents in owed:
        balances[member] -= cents
    return balances


def settle_up(balances):
    """Greedy settle: biggest debtor pays biggest creditor until all are zero.

    Returns a list of (from_member, to_member, cents). Not always the true
    minimum number of payments, but at most (people - 1) and easy to follow.
    """
    debtors = {m: -b for m, b in balances.items() if b < 0}
    creditors = {m: b for m, b in balances.items() if b > 0}
    payments = []
    while debtors and creditors:
        debtor = max(debtors, key=debtors.get)
        creditor = max(creditors, key=creditors.get)
        amount = min(debtors[debtor], creditors[creditor])
        payments.append((debtor, creditor, amount))
        debtors[debtor] -= amount
        creditors[creditor] -= amount
        if debtors[debtor] == 0:
            del debtors[debtor]
        if creditors[creditor] == 0:
            del creditors[creditor]
    return payments


def peso(cents):
    """Format cents for display: 123456 -> "₱1,234.56"."""
    return f"₱{cents / 100:,.2f}"
