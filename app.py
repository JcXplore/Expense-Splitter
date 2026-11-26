import os
import secrets
import sqlite3

from cs50 import SQL
from flask import Flask, abort, redirect, render_template, request

from helpers import compute_balances, peso, settle_up, split_equal, to_cents

app = Flask(__name__)
app.jinja_env.filters["peso"] = peso

# Create the database from schema.sql on first run
if not os.path.exists("expenses.db"):
    with sqlite3.connect("expenses.db") as conn, open("schema.sql") as f:
        conn.executescript(f.read())

db = SQL("sqlite:///expenses.db")


def get_group(code):
    """Look up a group by its URL code, or 404."""
    rows = db.execute("SELECT * FROM groups WHERE code = ?", code)
    if not rows:
        abort(404)
    return rows[0]


def get_members(group_id):
    return db.execute("SELECT id, name FROM members WHERE group_id = ? ORDER BY id", group_id)


@app.route("/", methods=["GET", "POST"])
def index():
    """Create a group with its members."""
    if request.method == "GET":
        return render_template("index.html")

    name = request.form.get("name", "").strip()
    # One member per line; drop blanks and duplicates, keep order
    members = list(dict.fromkeys(
        m.strip() for m in request.form.get("members", "").splitlines() if m.strip()
    ))
    if not name:
        return render_template("index.html", error="Give the group a name.", form=request.form), 400
    if len(members) < 2:
        return render_template("index.html", error="Add at least two members.", form=request.form), 400

    code = secrets.token_urlsafe(6)
    group_id = db.execute("INSERT INTO groups (name, code) VALUES (?, ?)", name, code)
    for member in members:
        db.execute("INSERT INTO members (group_id, name) VALUES (?, ?)", group_id, member)
    return redirect(f"/g/{code}")


@app.route("/g/<code>")
def group(code):
    """Members, expenses, balances and suggested payments for one group."""
    grp = get_group(code)
    members = get_members(grp["id"])
    names = {m["id"]: m["name"] for m in members}

    expenses = db.execute(
        "SELECT * FROM expenses WHERE group_id = ? ORDER BY created_at DESC, id DESC", grp["id"]
    )
    shares = db.execute(
        "SELECT member_id, share_cents FROM shares JOIN expenses ON expenses.id = shares.expense_id "
        "WHERE expenses.group_id = ?", grp["id"]
    )
    settlements = db.execute(
        "SELECT * FROM settlements WHERE group_id = ? ORDER BY id DESC", grp["id"]
    )

    # Paying an expense or sending a settlement adds to your balance;
    # your share of an expense or receiving a settlement subtracts from it.
    paid = [(e["paid_by"], e["amount_cents"]) for e in expenses]
    paid += [(s["from_member"], s["amount_cents"]) for s in settlements]
    owed = [(s["member_id"], s["share_cents"]) for s in shares]
    owed += [(s["to_member"], s["amount_cents"]) for s in settlements]

    balances = compute_balances(names, paid, owed)
    payments = settle_up(balances)

    return render_template(
        "group.html", group=grp, members=members, names=names, expenses=expenses,
        balances=balances, payments=payments, settlements=settlements,
    )


@app.route("/g/<code>/add", methods=["GET", "POST"])
def add(code):
    """Add an expense split equally among the chosen members."""
    grp = get_group(code)
    members = get_members(grp["id"])
    member_ids = {m["id"] for m in members}
    if request.method == "GET":
        return render_template("add.html", group=grp, members=members)

    description = request.form.get("description", "").strip()
    amount = to_cents(request.form.get("amount", ""))
    paid_by = request.form.get("paid_by", type=int)
    # Only accept members of this group (form data can't be trusted)
    sharers = sorted(set(request.form.getlist("shared_by", type=int)) & member_ids)

    error = None
    if not description:
        error = "Enter a description."
    elif amount is None:
        error = "Enter an amount above zero, like 900 or 12.50."
    elif paid_by not in member_ids:
        error = "Choose who paid."
    elif not sharers:
        error = "Choose at least one person to share the expense."
    if error:
        return render_template("add.html", group=grp, members=members, error=error, form=request.form), 400

    expense_id = db.execute(
        "INSERT INTO expenses (group_id, description, amount_cents, paid_by) VALUES (?, ?, ?, ?)",
        grp["id"], description, amount, paid_by,
    )
    for member_id, share in zip(sharers, split_equal(amount, len(sharers))):
        db.execute(
            "INSERT INTO shares (expense_id, member_id, share_cents) VALUES (?, ?, ?)",
            expense_id, member_id, share,
        )
    return redirect(f"/g/{code}")


@app.route("/g/<code>/settle", methods=["POST"])
def settle(code):
    """Record a suggested payment as done."""
    grp = get_group(code)
    member_ids = {m["id"] for m in get_members(grp["id"])}
    from_member = request.form.get("from_member", type=int)
    to_member = request.form.get("to_member", type=int)
    amount = request.form.get("amount_cents", type=int)
    if from_member not in member_ids or to_member not in member_ids or not amount or amount <= 0:
        abort(400)
    db.execute(
        "INSERT INTO settlements (group_id, from_member, to_member, amount_cents) VALUES (?, ?, ?, ?)",
        grp["id"], from_member, to_member, amount,
    )
    return redirect(f"/g/{code}")
