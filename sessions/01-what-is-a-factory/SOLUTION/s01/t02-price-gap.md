# t02 — the price gap is not a loss (ATL-WM-105)

The script output (run on `company/orders.csv` + `company/prices_us.csv` + `company/products.csv`):

```
current price (prices_us.csv): 2990
orders from 2026-11-01 at a different price: 640 x qty 640 at 2490
per-unit gap: 500
total gap: 320000
unit cost (products.csv): 2600
real loss per unit: 110
real loss total: 70400
```

The equation: sold 640 units at 2,490 while the current price is 2,990 — the visible gap is
(2,990 - 2,490) x 640 = 320,000 USD of "missed" revenue. But that number assumes every one of
those 640 buyers would have paid 2,990. The real loss is only on the margin: the unit cost is
2,600, so each of those sales made 2,490 - 2,600 = -110, and (2,600 - 2,490) x 640 = 70,400 USD.

Why this gap is not a loss: fewer people would have bought at the right price — the 2,490 price
is exactly what moved those 640 units, so counting their full price difference as "lost money"
invents buyers that never existed. The real loss is the 70,400 USD of margin below cost,
same as the lesson says.
