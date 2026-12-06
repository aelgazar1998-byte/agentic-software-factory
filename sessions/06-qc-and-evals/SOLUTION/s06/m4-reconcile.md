# Mission 4 — fan-out with a control total, on the real books

## The script and its output

Script (run against the real `company/` CSVs): join `supplier_invoices.csv` to `purchase_orders.csv` on `po_id`, compare billed unit cost against ordered unit cost and billed quantity against received quantity (`goods_receipts.csv`), then sum both sides.

    invoices 18 total billed 8159490 PO control total 8135490 delta 24000
    MISMATCH ('INV-3110', 'PO-2081', '2350', '2150')
    MISMATCH ('INV-3110', 'PO-2081', 'billed', '120', 'received', '100')

## The two totals and the difference

- 18 invoices checked; every one maps to a purchase order and a receipt.
- Total billed: 8,159,490 USD.
- Control total (the sum of `total_cost_usd` over the same 18 purchase orders — what was agreed): 8,135,490 USD.
- Difference: 8,159,490 − 8,135,490 = 24,000 USD.

## The one invoice that causes it

INV-3110 on PO-2081:

- billed 120 units at 2,350 USD against an ordered unit cost of 2,150 USD — 200 USD per unit too high × 120 units = 24,000 USD overbilled (the whole delta);
- it also bills 120 units while the receipt (REC-1562) holds only 100 — the receipt note already says "partial receipt — 20 units short".

Every other invoice matches its order and its receipt exactly. One line out of 18 is the entire difference — the control total found the month-scale problem, and the line-by-line pass named the row.
