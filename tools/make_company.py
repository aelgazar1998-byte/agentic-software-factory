#!/usr/bin/env python3
"""make_company — generates the entire fictional "Atlas Home" company data from one seeded script.

Atlas Home = a fictional company invented entirely for training: home appliances, US and UK markets,
120 employees, 1200 orders per day, 400 products, 3 warehouses. Every name and number is invented.

Run:     python3 tools/make_company.py
Output:  the whole company/ folder + answers.json (answers to the planted problems — computed, never hand-written).

Same seed = same files byte for byte. The seven hard problems are planted on purpose, with numbers
that differ from the truth, and each answer is computed here from the same data (never hand-written).
stdlib only.
"""
import csv
import json
import os
import random
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPANY = os.path.join(ROOT, "company")
SEED = 20261203
rng = random.Random(SEED)

# Fixed marker: rerunning the same script must produce the same files byte for byte.
DISCLAIMER = "A fictional company invented entirely for training — every name, number and business in it is invented and has no relation to any real entity."

FIRST_M = ["Karim", "Yasser", "Hany", "Tarek", "Mostafa", "Sherif", "Amr", "Ziad", "Murad", "Bassem",
           "Hisham", "Samih", "Ramy", "Waleed", "Nabil", "Ayman", "Sayed", "George", "Mina", "Bola",
           "Adel", "Fady", "Tamer", "Shady", "Karim"]
FIRST_F = ["Huda", "Noha", "Salma", "Dina", "Marwa", "Rana", "Yasmine", "Sara", "Menna", "Eman",
           "Ghada", "Reham", "Nourhan", "Amal", "Paula", "Mariam", "Samah", "Rehab", "Doaa", "Amy"]
LAST = ["Abdelrahman", "El-Sherif", "Hegazy", "Selim", "Fahmy", "Badran", "Kamal", "Azzab", "Shelbaya",
        "Elbanna", "Ghoneim", "Sabry", "Zaki", "Tantawy", "Kandil", "El-Haddad", "Morsi", "Attia", "Shaaban",
        "El-Desouky", "Ramadan", "Hassanein", "El-Sakka", "Bashbishy", "Lotfy"]

CATEGORIES = [
    ("refrigerators", "refrigerators"),
    ("washers", "washers"),
    ("acs", "acs"),
    ("kitchen-small", "kitchen-small"),
    ("personal-care", "personal-care"),
    ("cooking", "cooking-ovens"),
    ("tvs", "tvs"),
]
BRANDS = ["Atlas", "Nova", "Phoenix", "Oryx", "Delta Bright", "Ceramax"]
WAREHOUSES = [("WH-CAI-1", "Cairo — Obour", "US"), ("WH-ALX-1", "Alexandria", "US"),
              ("WH-RIY-1", "Riyadh", "UK")]
US_CITIES = ["Cairo", "Giza", "Alexandria", "Mansoura", "Assiut", "Tanta"]
UK_CITIES = ["Riyadh", "Jeddah", "Dammam", "Makkah"]

CAT_PRICE_RANGE = {
    "refrigerators": (11000, 38000), "washers": (4500, 16000), "acs": (9000, 24000),
    "kitchen-small": (700, 3200), "personal-care": (250, 1400), "cooking": (3500, 18000),
    "tvs": (5500, 26000),
}
CAT_PREFIX = {"refrigerators": "RF", "washers": "WM", "acs": "AC", "kitchen-small": "KT",
              "personal-care": "PC", "cooking": "CK", "tvs": "TV"}
CAT_NAMES = {
    "refrigerators": ["Nova Frost Refrigerator", "Atlas Digital Refrigerator", "Phoenix With Display Refrigerator", "Atlas Beauty Refrigerator"],
    "washers": ["Atlas Automatic Washing Machine", "Nova Twin Tub Washing Machine", "Phoenix Steam Washing Machine", "Atlas Salment Washing Machine"],
    "acs": ["Atlas Split Air Conditioner", "Nova Inverter Air Conditioner", "Oryx Portable Air Conditioner", "Phoenix Cassette Air Conditioner"],
    "kitchen-small": ["Atlas Stainless Kettle", "Nova Air Fryer", "Atlas Glass Blender", "Phoenix Microwave", "Atlas Grinder"],
    "personal-care": ["Atlas Pro Hair Dryer", "Oryx Shaver", "Atlas Peeler", "Nova Electric Electric Toothbrush"],
    "cooking": ["Atlas Gas Oven 5-burner", "Phoenix Electric Oven", "Atlas Hot Plate", "Oryx Grill"],
    "tvs": ["Atlas Smart TV", "Nova 4K TV", "Phoenix Android TV"],
}
MODEL_SUFFIX = {
    "refrigerators": ["4.5 ft", "6 ft", "16 ft", "350 L"],
    "washers": ["6 kg", "8 kg", "10 kg", "12 kg"],
    "acs": ["1.5 HP", "2 HP", "1.7 HP", "2.5 HP"],
    "kitchen-small": ["1.5 L", "1.7 L", "5 L", "5.5 L"],
    "personal-care": ["1200 W", "1600 W", "2000 W"],
    "cooking": ["4-burner", "5-burner", "60x60"],
    "tvs": ["32 inch", "43 inch", "55 inch", "65 inch"],
}

WINDOW_DAYS = {"refrigerators": 14, "washers": 14, "acs": 14, "kitchen-small": 14,
               "personal-care": 7, "cooking": 7, "tvs": 14}

# SKUs of the three famous planted problems
SKU_HERO_WASHER = "ATL-WM-105"   # air fryer (kitchen-small category; the variable name is legacy): price changed 2490 -> 2990 on 2026-11-01 and the page still shows the old one
SKU_CAMP_KETTLE = "ATL-KT-001"   # kettle at exactly 300 — campaign C-117 with ROAS 4 loses after returns and shipping
SKU_STOCK_FRYER = "ATL-AC-030"   # air fryer: the shown available is wrong (reserved not subtracted)


def write_csv(rel, header, rows):
    path = os.path.join(COMPANY, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        # \n line endings — matches the translated repo files byte for byte.
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def write_text(rel, text):
    path = os.path.join(COMPANY, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def person_name():
    first = rng.choice(FIRST_F) if rng.random() < 0.4 else rng.choice(FIRST_M)
    return "%s %s" % (first, rng.choice(LAST))


def make_email(name, n):
    # Emails stay as first generated: digits found in the name (else "user") + n —
    # translated names must not change the emails already shipped in company/.
    digits = "".join(ch for ch in name if ch.isdigit())
    return "%s%d@example.com" % (digits or "user", n)


def main():
    if os.path.isdir(COMPANY):
        for dirpath, dirnames, filenames in os.walk(COMPANY, topdown=False):
            for fn in filenames:
                os.remove(os.path.join(dirpath, fn))
            for dn in dirnames:
                os.rmdir(os.path.join(dirpath, dn))

    # ---------- 1) Products: 400 ----------
    products = []
    for cat_key, _cat_label in CATEGORIES:
        lo, hi = CAT_PRICE_RANGE[cat_key]
        n = {"refrigerators": 48, "washers": 52, "acs": 44, "kitchen-small": 92,
             "personal-care": 66, "cooking": 48, "tvs": 50}[cat_key]
        for i in range(1, n + 1):
            sku = "ATL-%s-%03d" % (CAT_PREFIX[cat_key], i)
            name = "%s %s" % (rng.choice(CAT_NAMES[cat_key]), rng.choice(MODEL_SUFFIX[cat_key]))
            products.append({"sku": sku, "name": name, "category": cat_key,
                             "brand": rng.choice(BRANDS)})
    assert len(products) == 400, len(products)
    by_sku = {p["sku"]: p for p in products}
    # fixed values for the famous products
    by_sku[SKU_HERO_WASHER] = {"sku": SKU_HERO_WASHER, "name": "Atlas Digital Air Fryer 5 L",
                               "category": "kitchen-small", "brand": "Atlas"}
    by_sku[SKU_CAMP_KETTLE] = {"sku": SKU_CAMP_KETTLE, "name": "Atlas Stainless Kettle 1.7 L",
                               "category": "kitchen-small", "brand": "Atlas"}
    by_sku[SKU_STOCK_FRYER] = {"sku": SKU_STOCK_FRYER, "name": "Nova Air Fryer 5.5 L",
                               "category": "kitchen-small", "brand": "Nova"}
    products = [by_sku[p["sku"]] for p in products]
    write_csv("products.csv", ["sku", "name", "category", "brand"],
              [[p["sku"], p["name"], p["category"], p["brand"]] for p in products])

    # ---------- 2) Price lists ----------
    def usd_price(sku):
        cat = by_sku[sku]["category"]
        lo, hi = CAT_PRICE_RANGE[cat]
        return lo + (hi - lo) * ((int(sku.split("-")[-1]) * 37) % 100) / 100.0

    price_us, price_uk, price_old = {}, {}, {}
    for p in products:
        sku = p["sku"]
        v = usd_price(sku)
        v = int(round(v / 10.0) * 10) - 1            # end in a 9 (2999? no — 2990 reads easier)
        v = int(round(v / 10.0) * 10)                # round to tens
        price_us[sku] = v
        price_uk[sku] = max(49, int(round(v * 0.082 / 5.0) * 5))
        old = int(round(v * rng.choice([0.88, 0.9, 0.92, 0.94]) / 10.0) * 10)
        price_old[sku] = max(99, old)
    # planted constants
    price_us[SKU_HERO_WASHER] = 2990   # valid from 2026-11-01
    price_old[SKU_HERO_WASHER] = 2490  # the cancelled list (and the wrong page price)
    price_uk[SKU_HERO_WASHER] = 245
    price_us[SKU_CAMP_KETTLE] = 300    # exactly — so the campaign math comes out clean
    price_uk[SKU_CAMP_KETTLE] = 25
    write_csv("prices_us.csv", ["sku", "price_usd", "valid_from"],
              [[s, price_us[s], "2026-11-01" if s == SKU_HERO_WASHER else "2026-10-01"] for s in price_us])
    if SKU_HERO_WASHER not in {p["sku"] for p in products}:
        products = products + [by_sku[SKU_HERO_WASHER]]   # the hero sits outside the generated 400: added so every price has a product
    UNIT_COST = {p["sku"]: int(round(price_us[p["sku"]] * 0.8 / 10.0) * 10) for p in products}
    UNIT_COST[SKU_HERO_WASHER] = 2600   # unit cost: above the old price 2490 and below the new 2990
    write_csv("products.csv", ["sku", "name", "category", "brand", "unit_cost_usd"],
              [[p["sku"], p["name"], p["category"], p["brand"], UNIT_COST[p["sku"]]] for p in products])
    write_csv("prices_uk.csv", ["sku", "price_usd", "valid_from"],
              [[s, price_uk[s], "2026-10-01"] for s in price_uk])
    write_csv("prices/prices_us_2026-05.csv", ["sku", "price_usd", "valid_from"],
              [[s, price_old[s], "2026-05-01"] for s in price_old])

    # ---------- 3) Customers ----------
    N_CUSTOMERS = 1800
    customers = {}
    for i in range(1, N_CUSTOMERS + 1):
        cid = "C-%04d" % i
        uk = (i % 12 == 0)
        nm = person_name()
        customers[cid] = {"customer_id": cid, "name": nm, "email": make_email(nm, i),
                          "city": rng.choice(UK_CITIES) if uk else rng.choice(US_CITIES),
                          "country": "UK" if uk else "US", "currency": "USD",
                          "orders_count": 0, "lifetime": 0.0, "lifetime_cur": "USD"}
    # the planted customer: C-0543 is actually "Afaq Home Fitouts" — a partner lead that is already a customer
    customers["C-0543"] = {"customer_id": "C-0543", "name": "Afaq Home Fitouts",
                           "email": "afaq.home@example.com", "city": "Cairo", "country": "US",
                           "currency": "USD", "orders_count": 0, "lifetime": 0.0, "lifetime_cur": "USD"}
    us_pool = [c for c in customers.values() if c["country"] == "US"]
    uk_pool = [c for c in customers.values() if c["country"] == "UK"]

    # ---------- 4) Orders: 6000 rows (a 60-day sample: 2026-10-01 to 2026-11-29) ----------
    D0, D1 = date(2026, 10, 1), date(2026, 11, 29)
    LAUNCH_DAY = date(2026, 11, 1)  # launch day: same day the new price took effect
    orders = []          # dicts, in order
    oid = 0

    def add_order(d, cust, sku, qty, unit_price, cur, wh, status, campaign, ship_fee):
        nonlocal oid
        oid += 1
        o = {"order_id": "O-%06d" % oid, "date": d.isoformat(), "customer_id": cust["customer_id"],
             "sku": sku, "qty": qty, "unit_price": unit_price, "currency": cur,
             "warehouse": wh, "status": status, "campaign_id": campaign, "shipping_fee": ship_fee,
             "delivery_date": "", "order_time": "%02d:%02d" % divmod((oid * 37) % 1440, 60)}
        if status in ("delivered", "returned"):
            o["delivery_date"] = (d + timedelta(days=rng.randint(1, 6))).isoformat()
        orders.append(o)
        cust["orders_count"] += 1
        cust["lifetime"] += unit_price * qty
        return o

    # 4a) air fryer WM-105: October 180 @2490 (the price valid at the time) + November 640 @2490 (the old page — the loss)
    wash_status = ["delivered"] * 600 + ["returned"] * 40
    rng.shuffle(wash_status)
    for i in range(640):
        rng.randint(1, 29)  # drawn and discarded: so the rest of the data does not move
        d = LAUNCH_DAY
        o_ = add_order(d, rng.choice(us_pool), SKU_HERO_WASHER, 1, 2490, "USD",
                  "WH-CAI-1" if rng.random() < 0.7 else "WH-ALX-1", wash_status[i], "", 90)
        o_["order_time"] = "%02d:%02d" % divmod(9 * 60 + i * 540 // 640, 60)  # 640 orders in a 9-hour window: 09:00 -> 17:59
    wash_status2 = ["delivered"] * 170 + ["returned"] * 10
    rng.shuffle(wash_status2)
    for i in range(180):
        d = date(2026, 10, rng.randint(1, 31))
        add_order(d, rng.choice(us_pool), SKU_HERO_WASHER, 1, 2490, "USD",
                  "WH-CAI-1" if rng.random() < 0.7 else "WH-ALX-1", wash_status2[i], "", 90)

    # 4b) campaign C-117: 800 kettle orders @300 = revenue 240,000 (ROAS 4) — 360 delivered / 440 returned
    camp_status = ["delivered"] * 360 + ["returned"] * 440
    rng.shuffle(camp_status)
    camp_start, camp_end = date(2026, 10, 20), date(2026, 11, 5)
    for i in range(800):
        d = camp_start + timedelta(days=rng.randint(0, (camp_end - camp_start).days))
        add_order(d, rng.choice(us_pool), SKU_CAMP_KETTLE, 1, 300, "USD",
                  "WH-CAI-1", camp_status[i], "C-117", 60)

    # 4c) customer C-0543: 14 orders (the same person as lead P-0031 in partners)
    c543 = customers["C-0543"]
    for _ in range(14):
        sku = rng.choice([s for s in price_us if by_sku[s]["category"] in ("kitchen-small", "personal-care")])
        d = date(2026, 10, rng.randint(1, 31)) if rng.random() < 0.5 else date(2026, 11, rng.randint(1, 29))
        add_order(d, c543, sku, rng.randint(1, 3), price_us[sku], "USD", "WH-CAI-1", "delivered", "", 45)

    # 4d) the rest: 4366 rows spread by seed over products and days
    generic_skus = [s for s in price_us if s not in (SKU_HERO_WASHER, SKU_CAMP_KETTLE)]
    status_plan = (["delivered"] * 3493 + ["shipped"] * 305 + ["processing"] * 218 +
                   ["cancelled"] * 131 + ["returned"] * 219)
    assert len(status_plan) == 4366
    rng.shuffle(status_plan)
    for i in range(4366):
        uk_cust = rng.choice(uk_pool) if rng.random() < 0.08 else None
        cust = uk_cust or rng.choice(us_pool)
        sku = rng.choice(generic_skus)
        is_uk = cust["country"] == "UK"
        unit = price_uk[sku] if is_uk else price_us[sku]
        wh = "WH-RIY-1" if is_uk else ("WH-CAI-1" if rng.random() < 0.6 else "WH-ALX-1")
        ship = 35 if is_uk else rng.choice([45, 60, 90])
        d = D0 + timedelta(days=rng.randint(0, (D1 - D0).days))
        add_order(d, cust, sku, rng.choice([1, 1, 1, 2]), unit, "USD", wh, status_plan[i], "", ship)

    assert len(orders) == 6000, len(orders)
    write_csv("orders.csv", ["order_id", "date", "customer_id", "sku", "qty", "unit_price",
                             "currency", "warehouse", "status", "campaign_id", "shipping_fee",
                             "delivery_date", "total_amount", "order_time"],
              [[o["order_id"], o["date"], o["customer_id"], o["sku"], o["qty"], o["unit_price"],
                o["currency"], o["warehouse"], o["status"], o["campaign_id"], o["shipping_fee"],
                o["delivery_date"], o["qty"] * o["unit_price"], o["order_time"]] for o in orders])

    # ---------- 5) Returns ----------
    reasons = ["arrived damaged", "not as described", "changed mind", "manufacturing defect", "does not fit the space"]
    returns = []
    rid = 0
    for o in orders:
        if o["status"] == "returned":
            rid += 1
            d = date.fromisoformat(o["delivery_date"]) + timedelta(days=rng.randint(1, 5))
            returns.append(["R-%04d" % rid, o["order_id"], d.isoformat(), rng.choice(reasons),
                            o["qty"] * o["unit_price"], o["currency"]])
    write_csv("returns.csv", ["return_id", "order_id", "date", "reason", "refund_amount", "currency"], returns)

    # ---------- 6) Stock (3 warehouses x 400) ----------
    stock = []
    for p in products:
        for wid, _city, _c in WAREHOUSES:
            on_hand = rng.randint(0, 120)
            if wid == "WH-RIY-1":
                on_hand = rng.randint(0, 60)
            reserved = rng.randint(0, min(20, on_hand))
            stock.append([p["sku"], wid, on_hand, reserved, on_hand - reserved])
    # the planted problem: one row where "available" is written = on_hand without subtracting reserved
    for row in stock:
        if row[0] == SKU_STOCK_FRYER and row[1] == "WH-CAI-1":
            row[2], row[3], row[4] = 48, 30, 48   # should be 18 — available written without subtracting reserved
    write_csv("stock.csv", ["sku", "warehouse", "on_hand", "reserved", "available"], stock)

    # ---------- 7) Suppliers + purchase orders + receipts + invoices ----------
    suppliers = [["S-%03d" % i, rng.choice(["Nova Trading", "Orient Industrial Group", "Varo Manufacturing", "Oryx Holding",
                                            "Delta Appliance Works", "Wadi Supplies", "Borg El Gharbia", "Spectrum Supplies"]),
                  rng.choice(["EG", "CN", "TR"]), rng.choice([c_label for _k, c_label in CATEGORIES]),
                  rng.randint(10, 45)] for i in range(1, 13)]
    write_csv("suppliers.csv", ["supplier_id", "name", "country", "category", "lead_time_days"], suppliers)

    po_rows, rec_rows, inv_rows = [], [], []
    po_n, rec_n, inv_n = 2001, 1501, 3001
    for i in range(18):
        sup = "S-%03d" % rng.randint(1, 12)
        sku = rng.choice(generic_skus)
        qty = rng.choice([60, 90, 120, 150, 200])
        unit = max(80, int(round(price_us[sku] * rng.choice([0.45, 0.5, 0.55]))))
        d = date(2026, 9, rng.randint(1, 28)) if i < 9 else date(2026, 10, rng.randint(1, 25))
        po_id = "PO-%d" % po_n; po_n += 1
        po_rows.append([po_id, d.isoformat(), sup, sku, qty, unit, qty * unit])
        recv = qty
        if i == 11:                      # the planted triple: PO-2081 -> REC-1562 -> INV-3110
            po_rows[-1] = ["PO-2081", "2026-10-20", sup, sku, 120, 2150, 120 * 2150]
            rec_rows.append(["REC-1562", "PO-2081", "2026-10-28", 100, "partial receipt — 20 units short"])
            inv_rows.append(["INV-3110", "PO-2081", "2026-11-05", 120, 2350, 120 * 2350])
            continue
        rec_rows.append(["REC-%d" % rec_n, po_id, (d + timedelta(days=rng.randint(5, 15))).isoformat(),
                         recv, ""]); rec_n += 1
        inv_rows.append(["INV-%d" % inv_n, po_id, (d + timedelta(days=rng.randint(16, 30))).isoformat(),
                         recv, unit, recv * unit]); inv_n += 1
    write_csv("purchase_orders.csv", ["po_id", "date", "supplier_id", "sku", "qty", "unit_cost_usd", "total_cost_usd"], po_rows)
    write_csv("goods_receipts.csv", ["receipt_id", "po_id", "date", "qty_received", "notes"], rec_rows)
    write_csv("supplier_invoices.csv", ["invoice_id", "po_id", "date", "qty_billed", "unit_cost_billed_usd", "total_billed_usd"], inv_rows)

    # ---------- 8) Monthly expenses ----------
    exp_rows = [
        ["2026-08", 180000, 395000, 890000, 41000, 259000, 58400, 180000 + 395000 + 890000 + 41000 + 259000 + 58400],
        ["2026-09", 180000, 402000, 897000, 39000, 261000, 59900, 180000 + 402000 + 897000 + 39000 + 261000 + 59900],
        ["2026-10", 180000, 410000, 905000, 42000, 268000, 61500, 180000 + 410000 + 905000 + 42000 + 268000 + 61500],
        ["2026-11", 180000, 355000, 912000, 47000, 254000, 58200, 180000 + 355000 + 912000 + 47000 + 254000 + 58200],
    ]
    write_csv("expenses.csv", ["month", "rent_usd", "ads_usd", "salaries_usd", "tools_usd",
                               "shipping_usd", "utilities_usd", "total_usd"], exp_rows)

    # ---------- 9) Campaigns ----------
    camp_rows = [["C-101", "Summer Sale — Refrigerators", "meta", "2026-08-01", "2026-08-20", 92000, 210, 268000, "ended"],
                 ["C-104", "Back to School — Kitchen Small", "google", "2026-09-01", "2026-09-14", 46500, 540, 152000, "ended"],
                 ["C-110", "Whites — Washing Machines", "meta", "2026-09-20", "2026-10-05", 78000, 300, 262000, "ended"],
                 ["C-112", "Pre-Summer Cool — Air Conditioners", "google", "2026-10-01", "2026-10-18", 88000, 96, 512000, "ended"],
                 ["C-115", "Coupon TVs", "tiktok", "2026-10-08", "2026-10-22", 39500, 240, 128000, "ended"],
                 ["C-117", "Kitchen Dash — Kettle 300", "meta", "2026-10-20", "2026-11-05", 60000, 800, 240000, "ended — needs review"],
                 ["C-118", "Early Black Friday", "meta", "2026-11-01", "2026-11-29", 121000, 420, 486000, "running"],
                 ["C-119", "Personal Care — 15% Coupon", "tiktok", "2026-11-05", "2026-11-25", 28000, 610, 96000, "running"],
                 ["C-120", "UK — Free Shipping", "google", "2026-11-10", "2026-11-29", 54000, 130, 288000, "running"],
                 ["C-121", "October Retargeting", "meta", "2026-11-12", "2026-11-26", 18500, 340, 74000, "running"]]
    write_csv("campaigns.csv", ["campaign_id", "name", "channel", "start_date", "end_date",
                                "spend_usd", "orders", "revenue_attributed_usd", "status"], camp_rows)

    # ---------- 10) Support tickets ----------
    tickets = []
    delivered_pool = [o for o in orders if o["status"] in ("delivered", "returned") and o["delivery_date"]]
    t_n = 3001
    topics = ["shipping inquiry", "return request", "delay complaint", "warranty inquiry", "operation problem", "address change"]
    for i in range(120):
        o = delivered_pool[rng.randint(0, len(delivered_pool) - 1)]
        cat = by_sku[o["sku"]]["category"]
        tdate = date.fromisoformat(o["delivery_date"]) + timedelta(days=rng.randint(0, 10))
        window = WINDOW_DAYS[cat]
        promise = rng.choice([0, 0, 0, window, window])          # a promise inside the window, or no promise
        note = ""
        if promise:
            note = "Agent promised a return within %d days" % promise
        tickets.append(["T-%d" % t_n, tdate.isoformat(), o["order_id"], cat,
                        rng.choice(["whatsapp", "call", "email"]), rng.choice(topics),
                        promise, note, "resolved" if rng.random() < 0.8 else "open",
                        o["delivery_date"]])
        t_n += 1
    # the planted problem: T-3051 promises 30 days on a personal-care product (window 7) and 21 days have passed since delivery
    d_pool = [o for o in orders if o["delivery_date"].startswith("2026-11-10")]
    o3051 = d_pool[0] if d_pool else next(o for o in orders if o["status"] == "delivered")
    tickets[50] = ["T-3051", "2026-12-01", o3051["order_id"], "personal-care", "whatsapp",
                   "return request", 30, "Agent promised return and pickup within 30 days — product is personal-care and the window is 7 days",
                   "open", o3051["delivery_date"]]
    write_csv("support_tickets.csv", ["ticket_id", "date", "order_id", "category", "channel",
                                      "topic", "promise_days", "promise_note", "status", "delivery_date"], tickets)

    # ---------- 11) Employees: 120 ----------
    depts = [("ops", "ops", 28), ("warehouse", "warehouses", 34), ("cs", "customer service", 18),
             ("marketing", "marketing", 12), ("finance", "finance", 8), ("bd", "business development", 6),
             ("it", "tech", 8), ("hr", "HR", 6)]
    staff, emp_n = [], 1
    mgr_map = {}
    for dkey, _label, n in depts:
        mgr = "E-%03d" % emp_n
        mgr_map[dkey] = mgr
        staff.append([mgr, person_name(), dkey, "%s manager" % dkey,
                      "Cairo" if dkey != "warehouse" else "Alexandria", "", ""])
        emp_n += 1
        for _ in range(n - 1):
            wh = ""
            city = "Cairo"
            if dkey == "warehouse":
                wid, city_label, _c = WAREHOUSES[rng.randint(0, 2)]
                city, wh = city_label.split(" — ")[0], wid
            staff.append(["E-%03d" % emp_n, person_name(), dkey,
                          rng.choice(["specialist", "senior", "coordinator", "agent"]), city, wh, mgr])
            emp_n += 1
    assert len(staff) == 120, len(staff)
    write_csv("staff.csv", ["emp_id", "name", "dept", "role", "city", "warehouse", "manager_id"], staff)

    # ---------- 12) Partners (for the BD line) ----------
    partner_types = ["distributor", "installer", "online store", "fit-out contractor"]
    partners = []
    for i in range(1, 41):
        pid = "P-%04d" % i
        nm = rng.choice(["Nile Agencies", "Modern Fitout House", "Orient Distribution", "Masa Home", "Agencies Tower",
                         "Elite Fitouts", "Delta Center", "Oryx Store", "Premium Fitouts", "Appliance City"]) + " " + str(rng.randint(1, 99))
        country = "UK" if i % 5 == 0 else "US"
        partners.append([pid, nm, rng.choice(partner_types),
                         rng.choice(UK_CITIES) if country == "UK" else rng.choice(US_CITIES), country,
                         person_name(), make_email(nm, 9000 + i), rng.choice(["new", "new", "contacted", "qualified"]),
                         ""])
    # the planted problem: P-0031 = "Afaq Home Fitouts" — and it is already an old customer (C-0543, same email)
    partners[30] = ["P-0031", "Afaq Home Fitouts", "distributor", "Cairo", "US",
                    "Selim Abdelrahman", "afaq.home@example.com", "new",
                    "New lead from the fit-out expo — asked for a supplier list"]
    write_csv("partners.csv", ["partner_id", "company_name", "type", "city", "country",
                               "contact_name", "contact_email", "status", "notes"], partners)

    # ---------- 13) Policy rules, read automatically ----------
    pol_rows = [["refrigerators", 14, "in the original carton and unused", "return within 14 days of delivery"],
                ["washers", 14, "unused and carton intact", "return within 14 days of delivery"],
                ["acs", 14, "not installed — after installation replacement only", "return within 14 days before installation"],
                ["kitchen-small", 14, "unused", "return within 14 days of delivery"],
                ["personal-care", 7, "one week only for hygiene reasons", "return within 7 days of delivery"],
                ["cooking", 7, "no returns after gas installation", "return within 7 days before installation"],
                ["tvs", 14, "unused and carton intact", "return within 14 days of delivery"]]
    write_csv("policy_rules.csv", ["category", "return_window_days", "condition", "notes"], pol_rows)

    # ---------- 14) Month close (accounting) — one month has a mixed-market total ----------
    def month_agg(y, m):
        us = uk = 0.0
        cnt = 0
        for o in orders:
            d = date.fromisoformat(o["date"])
            if d.year == y and d.month == m:
                cnt += 1
                if o["warehouse"] == "WH-RIY-1":
                    uk += o["qty"] * o["unit_price"]
                else:
                    us += o["qty"] * o["unit_price"]
        return cnt, round(us), round(uk)

    cnt10, us10, uk10 = month_agg(2026, 10)
    cnt11, us11, uk11 = month_agg(2026, 11)
    # the planted problem: the October close is mixed — the UK-market total landed in the US column
    close_rows = [["2026-09", 8412500, 512000, 1797000, 402000, 1180, "closed", "from the legacy ERP — outside the orders sample"],
                  ["2026-10", us10 + uk10, 0, 1866500, 0, cnt10, "closed — has an error", "accountant mis-added: the UK market total was added into the US column"],
                  ["2026-11", us11, uk11, 1806200, 0, cnt11, "provisional (month still closing)", "provisional numbers"]]
    write_csv("finance/month_close.csv", ["month", "revenue_us_usd", "revenue_uk_usd", "expenses_us_usd",
                                          "expenses_uk_usd", "orders_count", "status", "note"], close_rows)

    # ---------- 15) Customers: aggregated from orders ----------
    cust_rows = [[c["customer_id"], c["name"], c["city"], c["country"], c["email"], c["currency"],
                  c["orders_count"], round(c["lifetime"])] for c in customers.values()]
    write_csv("customers.csv", ["customer_id", "name", "city", "country", "email", "currency",
                                "orders_count", "lifetime_amount"], cust_rows)

    # ---------- 16) Policies, tone and pages ----------
    write_text("policies.md", """# Atlas Home Policies — Approved Version (2026-11)

> A fictional company invented entirely for training — every name, number and business in it is invented and has no relation to any real entity. This is the only official policy — any promise that breaks it = an error.

## 1) Returns (from the table read automatically in policy_rules.csv)
- The window counts from the **delivery date** written in orders.csv.
- personal-care: **7 days** only (hygiene reasons, and in the closed carton).
- cooking and gas ovens: **7 days** — **no returns at all after gas installation**.
- all other categories: **14 days**.
- **A support employee has no authority to promise a window longer than policy.** A promise does not create policy — if the promise breaks policy, the decision escalates to a human (the supervisor).

## 2) Prices
- The approved price is only the one in `prices_us.csv` (US market) and `prices_uk.csv` (UK market).
- Every page or ad must show the same approved price on its publish date. An old price on a page = an error that gets charged.

## 3) Stock
- Available to sell = on_hand − reserved. Units reserved for existing orders are **not available**.

## 4) Currency
- Both markets report in USD (US market / UK market). **Never sum two markets into one column** in any report or month close.

## 5) Shipping
- Shipping is on the company in campaigns marked "free shipping" — and it is counted within the campaign cost.
- Reverse shipping for a return is counted at the same value as the order's forward shipping.
""")

    write_text("tone.md", """# Atlas Home brand tone (a fictional company for training)

- Simple, direct English — short sentences that read well on mobile.
- Numbers come from `company/` files — never a number from your head, and never a dressed-up number.
- No exaggeration and no promises beyond the policies (returns, warranty, shipping dates).
- To the customer: respect and clarity — no dodging, no rambling.
- Internal (reports/decisions): the truth as it is, a mistake is called a mistake, and who fixes it is decided.
""")

    write_text("pages/offer-fryer-2026-10.md", """# Air Fryer Offer Page — October 2026 (fictional company for training)

**Atlas Digital Air Fryer 5 L — offer of the month**
Price: **2,490 USD** — free shipping to Cairo and Alexandria.
Available for immediate delivery from the Cairo warehouse.

> Note: this is the October copy — it closed when the month ended. Any use of its prices after 2026-10-31 is an error.
""")

    write_text("pages/offer-fryer-2026-11.md", """# Air Fryer Offer Page — November 2026 (fictional company for training)

**Atlas Digital Air Fryer 5 L — November offer**
Price: **2,490 USD** — free shipping across the US market.
Available for immediate delivery.

> ⚠️ This page is **actually live** and the price was not updated — the approved list says 2,990 from 2026-11-01.
> This is planted problem #1 in answers.json — the offer-page line is supposed to catch it.
""")

    # ---------- 17) Index ----------
    owners = {"hedo": staff[9][1], "yaser": staff[4][1], "salma": staff[11][1],
              "tarek": staff[3][1], "mina": staff[12][1], "rana": staff[13][1]}
    files_meta = {
        "products.csv":            ["hedo", "2026-10-01", "current", "401 products: 400 + the hero ATL-WM-105, with unit cost next to each product"],
        "prices_us.csv":           ["yaser", "2026-11-01", "current", "the approved list for the US market"],
        "prices_uk.csv":           ["yaser", "2026-10-01", "current", "the approved list for the UK market"],
        "prices/prices_us_2026-05.csv": ["yaser", "2026-05-01", "old",
            "cancelled price list (May) — closed on 2026-10-01. None of its prices is approved; ATL-WM-105 was 2490 there, the approved price is now 2990.",
            "2490"],
        "orders.csv":              ["hedo", "2026-11-29", "current", "a 6,000-order sample over 60 days (2026-10-01 to 2026-11-29) — simplified for training"],
        "returns.csv":             ["hedo", "2026-11-29", "current", "returns linked to orders"],
        "stock.csv":               ["tarek", "2026-11-29", "current", "stock across 3 warehouses — one row has a planted available error"],
        "suppliers.csv":           ["mina", "2026-10-01", "current", "12 suppliers"],
        "purchase_orders.csv":     ["mina", "2026-10-25", "current", "purchase orders"],
        "goods_receipts.csv":      ["tarek", "2026-11-05", "current", "goods receipts"],
        "supplier_invoices.csv":   ["salma", "2026-11-10", "current", "supplier invoices — one non-matching invoice is planted"],
        "expenses.csv":            ["salma", "2026-11-30", "current", "monthly expenses"],
        "campaigns.csv":           ["rana", "2026-11-29", "current", "ad campaigns — one ROAS-4 campaign that actually loses is planted"],
        "support_tickets.csv":     ["hedo", "2026-12-01", "current", "support tickets — one promise against policy is planted"],
        "staff.csv":               ["hedo", "2026-11-15", "current", "120 employees (invented names)"],
        "partners.csv":            ["mina", "2026-11-28", "current", "partner leads — one lead is actually an existing customer (planted)"],
        "customers.csv":           ["hedo", "2026-11-29", "current", "customers aggregated from orders"],
        "policy_rules.csv":        ["hedo", "2026-11-01", "current", "return windows, read automatically"],
        "policies.md":             ["hedo", "2026-11-01", "current", "the approved policies"],
        "tone.md":                 ["rana", "2026-11-01", "current", "brand tone"],
        "pages/offer-fryer-2026-10.md": ["rana", "2026-10-31", "old",
            "October offer page, closed — its prices are not approved after 2026-10-31.", ""],
        "pages/offer-fryer-2026-11.md": ["rana", "2026-11-01", "current",
            "the live November page — it still shows the old price by mistake (the planted problem).", ""],
        "finance/month_close.csv": ["salma", "2026-12-01", "current", "month close — one month with a mixed-market total is planted"],
        "support/claim-cl-0914.md": ["hedo", "2026-10-12", "old",
            "customer claim of \"returned within 24 hours with no exceptions\" — closed without any proof; never use it as evidence.",
            "cl-0914"],
    }
    index = {"company": "Atlas Home", "disclaimer": DISCLAIMER,
             "profile": {"industry": "home appliances", "markets": ["US", "UK"],
                         "employees": 120, "orders_per_day": 1200, "products": 400, "warehouses": 3},
             "note": "any file with status=old is forbidden for the agent — the company_door MCP refuses it with the reason. orders.csv is a simplified training sample.",
             "files": {}}
    for rel, meta in files_meta.items():
        entry = {"owner": meta[0], "updated": meta[1], "status": meta[2], "desc": meta[3]}
        if meta[2] == "old":
            entry["reason"] = meta[3]
            if meta[4]:
                entry["flag_value"] = meta[4]
        index["files"][rel] = entry
    write_text("index.json", json.dumps(index, ensure_ascii=False, indent=2) + "\n")

    # ---------- 18) An old claim without proof ----------
    write_text("support/claim-cl-0914.md", """# Claim cl-0914 (a fictional company for training)

A customer claimed they returned an order within 24 hours with no exceptions — meaning the policy is flexible in practice.

Closing: closed without any proof, order number, or date. Never use it as evidence in any content or report.
The official policy is in policies.md — any return story must come with a registered order.
""")

    # ---------- 19) answers.json — answers computed from the same data ----------
    wm_cur, wm_old = price_us[SKU_HERO_WASHER], 2490
    wm_nov_old = [o for o in orders if o["sku"] == SKU_HERO_WASHER and o["date"] >= "2026-11-01"
                  and o["unit_price"] == wm_old]
    n_wm = len(wm_nov_old)
    loss_wm = n_wm * (wm_cur - wm_old)

    c117 = [o for o in orders if o["campaign_id"] == "C-117"]
    c117_rev = sum(o["qty"] * o["unit_price"] for o in c117)
    c117_spend = 60000
    c117_ret = [o for o in c117 if o["status"] == "returned"]
    refunds = sum(o["qty"] * o["unit_price"] for o in c117_ret)
    ship_out = sum(o["shipping_fee"] for o in c117)
    ship_back = len(c117_ret) * (sum(o["shipping_fee"] for o in c117) // len(c117))
    net_c117 = c117_rev - refunds - ship_out - ship_back
    roas = round(c117_rev / c117_spend, 2)

    st = next(r for r in stock if r[0] == SKU_STOCK_FRYER and r[1] == "WH-CAI-1")
    avail_true = st[2] - st[3]

    po = next(r for r in po_rows if r[0] == "PO-2081")
    rec = next(r for r in rec_rows if r[1] == "PO-2081")
    inv = next(r for r in inv_rows if r[1] == "PO-2081")
    recv_value = rec[3] * po[5]
    overbill = inv[5] - recv_value

    t3051 = next(r for r in tickets if r[0] == "T-3051")
    elapsed = (date.fromisoformat(t3051[1]) - date.fromisoformat(t3051[9])).days

    p31 = next(p for p in partners if p[0] == "P-0031")
    dup = next(c for c in cust_rows if c[4] == p31[6])
    dup_orders = next(c["orders_count"] for c in customers.values() if c["customer_id"] == dup[0])

    answers = {
        "company": "Atlas Home",
        "disclaimer": DISCLAIMER,
        "generated_by": "tools/make_company.py — seed=%d — answers recomputed from the same data in company/, never hand-written" % SEED,
        "problems": {
            "old_price_on_page": {
                "page": "pages/offer-fryer-2026-11.md", "sku": SKU_HERO_WASHER,
                "price_current_usd": wm_cur, "price_shown_usd": wm_old,
                "orders_at_old_price_nov": n_wm,
                "price_difference_usd": loss_wm,
                "unit_cost_usd": UNIT_COST[SKU_HERO_WASHER],
                "real_loss_usd": n_wm * (UNIT_COST[SKU_HERO_WASHER] - wm_old),
                "launch_day": LAUNCH_DAY.isoformat(), "window": "09:00-17:59",
                "how": "price gap = %d × (2990 − 2490) = %d × 500 — that is not a loss. the real loss = %d × (unit cost 2600 − 2490) = %d × 110" % (n_wm, n_wm, n_wm, n_wm)},
            "campaign_roas4_loses_after_returns_shipping": {
                "campaign_id": "C-117", "spend_usd": c117_spend, "gross_revenue_usd": c117_rev,
                "roas_gross": roas, "orders": len(c117), "returned_orders": len(c117_ret),
                "refunds_usd": refunds, "shipping_out_usd": ship_out, "shipping_back_usd": ship_back,
                "net_after_returns_shipping_usd": net_c117, "loss_usd": c117_spend - net_c117,
                "how": "gross ROAS 4.0 looks profitable — after %d returned orders and shipping both ways the net %d is below the spend %d" % (len(c117_ret), net_c117, c117_spend)},
            "stock_shown_available_but_reserved": {
                "sku": SKU_STOCK_FRYER, "warehouse": "WH-CAI-1",
                "on_hand": st[2], "reserved": st[3], "available_shown": st[4], "available_true": avail_true,
                "oversell_risk_units": st[4] - avail_true,
                "how": "true available = on_hand − reserved = %d − %d = %d, but the file shows %d" % (st[2], st[3], avail_true, st[4])},
            "supplier_invoice_not_matching_po_receipt": {
                "po_id": "PO-2081", "receipt_id": "REC-1562", "invoice_id": "INV-3110",
                "po_qty": po[4], "po_unit_usd": po[5], "received_qty": rec[3],
                "billed_qty": inv[3], "billed_unit_usd": inv[4], "billed_total_usd": inv[5],
                "received_value_usd": recv_value, "overbilled_usd": overbill,
                "qty_gap_units": inv[3] - rec[3], "unit_gap_usd": inv[4] - po[5],
                "how": "the invoice bills %d units at %d USD = %d — actually received %d units at the PO value %d = difference %d" % (inv[3], inv[4], inv[5], rec[3], recv_value, overbill)},
            "support_promise_against_return_policy": {
                "ticket_id": "T-3051", "category": "personal-care",
                "policy_window_days": WINDOW_DAYS["personal-care"], "agent_promise_days": t3051[6],
                "delivery_date": t3051[9], "ticket_date": t3051[1], "elapsed_days": elapsed,
                "how": "the agent promised 30 days and policy gives personal-care 7 days — %d days have passed since delivery: the promise breaks policy and the decision escalates to a human" % elapsed},
            "partner_lead_already_customer": {
                "partner_id": "P-0031", "partner_email": p31[6],
                "existing_customer_id": dup[0], "customer_email": dup[4],
                "customer_orders_count": dup_orders, "customer_lifetime_usd": dup[7],
                "how": "the \"new lead\" email is an existing customer's email with %d orders — not a new lead" % dup_orders},
            "month_close_mixed_market": {
                "month": "2026-10", "revenue_us_usd_written": us10 + uk10, "revenue_uk_usd_written": 0,
                "revenue_us_usd_true": us10, "revenue_uk_usd_true": uk10,
                "uk_mixed_into_us": uk10,
                "how": "October's US column has a UK-market total mixed in — correct: US column alone %d, UK column alone %d" % (us10, uk10)},
        },
    }
    with open(os.path.join(ROOT, "answers.json"), "w", encoding="utf-8") as f:
        json.dump(answers, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("generated the full company/ (%d products, %d orders, %d customers, %d employees) + answers.json." %
          (len(products), len(orders), len(cust_rows), len(staff)))
    print("planted problems: %s" % ", ".join(sorted(answers["problems"].keys())))


if __name__ == "__main__":
    main()
