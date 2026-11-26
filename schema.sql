CREATE TABLE groups (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    code TEXT UNIQUE NOT NULL        -- short random code used in the URL
);

CREATE TABLE members (
    id INTEGER PRIMARY KEY,
    group_id INTEGER NOT NULL REFERENCES groups(id),
    name TEXT NOT NULL
);

CREATE TABLE expenses (
    id INTEGER PRIMARY KEY,
    group_id INTEGER NOT NULL REFERENCES groups(id),
    description TEXT NOT NULL,
    amount_cents INTEGER NOT NULL,   -- store money as whole cents, not floats
    paid_by INTEGER NOT NULL REFERENCES members(id),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE shares (
    expense_id INTEGER NOT NULL REFERENCES expenses(id),
    member_id INTEGER NOT NULL REFERENCES members(id),
    share_cents INTEGER NOT NULL,
    PRIMARY KEY (expense_id, member_id)
);

-- A payment someone marked as done ("Ben paid Ana ₱300")
CREATE TABLE settlements (
    id INTEGER PRIMARY KEY,
    group_id INTEGER NOT NULL REFERENCES groups(id),
    from_member INTEGER NOT NULL REFERENCES members(id),
    to_member INTEGER NOT NULL REFERENCES members(id),
    amount_cents INTEGER NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
