# make_db.py -- builds shop.db, a tiny sqlite shop with one orders table (fictional data, dollars).
# Run it: python3 make_db.py   (safe to run twice; it rebuilds the file from scratch)
import os, sqlite3

DB = "shop.db"
ROWS = [
    (1, "Nova Cafe", 120.50, "paid",     "2026-12-18"),
    (2, "Blue Desk",  89.99, "paid",     "2026-12-18"),
    (3, "Rally Gear", 240.00, "paid",    "2026-12-18"),
    (4, "Nova Cafe",  60.00, "refunded", "2026-12-18"),
    (5, "Blue Desk",  75.25, "pending",  "2026-12-17"),
    (6, "Rally Gear", 199.99, "paid",    "2026-12-17"),
    (7, "Nova Cafe",  45.00, "paid",     "2026-12-16"),
    (8, "Blue Desk",  310.10, "refunded", "2026-12-16"),
    (9, "Rally Gear", 55.55, "paid",     "2026-12-15"),
    (10, "Nova Cafe", 20.00, "pending",  "2026-12-15"),
]

if os.path.exists(DB):
    os.remove(DB)
conn = sqlite3.connect(DB)
conn.execute("CREATE TABLE orders (id INTEGER, customer TEXT, amount REAL, status TEXT, order_date TEXT)")
conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", ROWS)
conn.commit()
n = conn.execute("SELECT count(*) FROM orders").fetchone()[0]
conn.close()
print("shop.db ready: %d orders" % n)
