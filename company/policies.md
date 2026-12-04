# Atlas Home Policies — Approved Version (2026-11)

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
