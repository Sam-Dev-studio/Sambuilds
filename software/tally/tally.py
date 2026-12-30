#!/usr/bin/env python3
"""tally: a private, offline expense tracker for the terminal."""
import argparse
import csv
import os
import sqlite3
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY,
    spent_on TEXT NOT NULL,
    cents INTEGER NOT NULL CHECK (cents > 0),
    category TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS budgets (
    category TEXT PRIMARY KEY,
    cents INTEGER NOT NULL CHECK (cents > 0)
);
"""


def connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db


def to_cents(text):
    """Parse a money amount exactly (no floating point)."""
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"not an amount: {text!r}") from None
    if not value.is_finite() or value <= 0 or value > 10**12:
        raise argparse.ArgumentTypeError("amount must be a positive number")
    if value != value.quantize(Decimal("0.01")):
        raise argparse.ArgumentTypeError("use at most two decimal places")
    return int(value * 100)


def iso_day(text):
    try:
        return date.fromisoformat(text).isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError("use YYYY-MM-DD") from None


def iso_month(text):
    iso_day(f"{text}-01")
    return text


def money(cents):
    return f"{cents // 100:,}.{cents % 100:02d}"


def add(db, cents, category, note="", spent_on=None):
    with db:
        cur = db.execute(
            "INSERT INTO expenses (spent_on, cents, category, note) VALUES (?, ?, ?, ?)",
            (spent_on or date.today().isoformat(), cents, category.lower(), note),
        )
    return cur.lastrowid


def remove(db, expense_id):
    with db:
        return db.execute("DELETE FROM expenses WHERE id = ?", (expense_id,)).rowcount > 0


def set_budget(db, category, cents):
    with db:
        db.execute(
            "INSERT INTO budgets VALUES (?, ?) ON CONFLICT(category) DO UPDATE SET cents = excluded.cents",
            (category.lower(), cents),
        )


def rows(db, month=None):
    return db.execute(
        "SELECT id, spent_on, cents, category, note FROM expenses "
        "WHERE ? IS NULL OR substr(spent_on, 1, 7) = ? ORDER BY spent_on, id",
        (month, month),
    ).fetchall()


def report(db, month):
    """Return (category, spent, budget or None), biggest spend first."""
    spent = dict(db.execute(
        "SELECT category, SUM(cents) FROM expenses WHERE substr(spent_on, 1, 7) = ? GROUP BY category",
        (month,),
    ))
    budgets = dict(db.execute("SELECT category, cents FROM budgets"))
    names = sorted(set(spent) | set(budgets), key=lambda n: (-spent.get(n, 0), n))
    return [(n, spent.get(n, 0), budgets.get(n)) for n in names]


def safe_cell(text):
    """Stop spreadsheet apps from running exported text as a formula."""
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


def export_csv(db, out):
    writer = csv.writer(out)
    writer.writerow(["id", "date", "amount", "category", "note"])
    for i, day, cents, category, note in rows(db):
        writer.writerow([i, day, f"{cents // 100}.{cents % 100:02d}", safe_cell(category), safe_cell(note)])


def build_parser():
    p = argparse.ArgumentParser(prog="tally", description=__doc__)
    p.add_argument("--db", default=os.environ.get("TALLY_DB", str(Path.home() / ".tally.db")))
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("add", help="record an expense")
    a.add_argument("amount", type=to_cents)
    a.add_argument("category")
    a.add_argument("note", nargs="?", default="")
    a.add_argument("--date", type=iso_day)
    ls = sub.add_parser("list", help="show expenses")
    ls.add_argument("--month", type=iso_month)
    rm = sub.add_parser("remove", help="delete an expense by id")
    rm.add_argument("id", type=int)
    b = sub.add_parser("budget", help="set a monthly budget")
    b.add_argument("category")
    b.add_argument("amount", type=to_cents)
    r = sub.add_parser("report", help="monthly totals against budgets")
    r.add_argument("--month", type=iso_month, default=date.today().isoformat()[:7])
    sub.add_parser("export", help="write all expenses as CSV to stdout")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    db = connect(args.db)
    try:
        if args.command == "add":
            print(f"Added #{add(db, args.amount, args.category, args.note, args.date)}")
        elif args.command == "list":
            for i, day, cents, category, note in rows(db, args.month):
                print(f"{i:>4}  {day}  {money(cents):>12}  {category:<14} {note}")
        elif args.command == "remove":
            if not remove(db, args.id):
                print(f"tally: no expense #{args.id}", file=sys.stderr)
                return 1
            print(f"Removed #{args.id}")
        elif args.command == "budget":
            set_budget(db, args.category, args.amount)
            print(f"Budget for {args.category.lower()}: {money(args.amount)}")
        elif args.command == "report":
            print(f"Report for {args.month}")
            total = 0
            for category, spent, budget in report(db, args.month):
                total += spent
                line = f"{category:<14} {money(spent):>12}"
                if budget:
                    filled = min(20, spent * 20 // budget)
                    line += f"  [{'#' * filled:<20}] {spent * 100 // budget}%"
                    if spent > budget:
                        line += "  OVER"
                print(line)
            print(f"{'total':<14} {money(total):>12}")
        else:
            export_csv(db, sys.stdout)
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
