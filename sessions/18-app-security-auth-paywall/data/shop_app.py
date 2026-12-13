#!/usr/bin/env python3
"""Atlas Shop — PRACTICE APP, invented for training (session 18).

A deliberately vulnerable mini shop used to prove session 18 idea: the
classic injection trio (SQL injection, path traversal, XSS). Do NOT copy
this code anywhere — it is wrong on purpose.

Usage:
    python3 shop_app.py search  "<term>"    # product search (SQL)
    python3 shop_app.py invoice "<name>"    # invoice file reader
    python3 shop_app.py preview "<text>"    # review preview (HTML)
"""
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def db():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE products (name TEXT, price_usd REAL, hidden INT)")
    rows = [
        ("Atlas Water Magic 105", 2990.00, 0),
        ("Atlas Breeze AC 030", 14900.00, 0),
        ("Atlas Compact Washer", 4300.00, 0),
        ("Atlas Mini Blender", 899.00, 0),
        ("Atlas Desk Fan 12", 349.00, 0),
        # unreleased prototype — must never appear in search results
        ("Atlas Proto Fryer (internal)", 999.00, 1),
    ]
    conn.executemany("INSERT INTO products VALUES (?,?,?)", rows)
    conn.commit()
    return conn


def search(term):
    conn = db()
    # VULNERABLE: the term is glued into the SQL string.
    sql = ("SELECT name, price_usd FROM products "
           "WHERE name LIKE '%" + term + "%' AND hidden = 0")
    for name, price in conn.execute(sql):
        print(f"{name} — {price:.2f} USD")


def invoice(name):
    folder = os.path.join(HERE, "invoices")
    # VULNERABLE: the name is used as given, ../ climbs out of the folder.
    path = os.path.join(folder, name)
    with open(path, encoding="utf-8") as f:
        print(f.read())


def preview(text):
    # VULNERABLE: the text is echoed as-is; a browser would run it as HTML.
    print(text)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("search", "invoice", "preview"):
        print(__doc__)
        sys.exit(2)
    {"search": search, "invoice": invoice, "preview": preview}[sys.argv[1]](sys.argv[2])
