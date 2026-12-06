# SOLUTION — how the session 06 missions were solved

Every repo number below was produced by running a command against the repo files; the
practice-file answers come from `data/` (PRACTICE DATA - invented for training).
`check_s06.py` passes on this folder with 7/7.

Commands actually run (from the repo root, `business-factory/`):

- `shasum -a 256 runs/2026-12-03-weekly-report-1/v1.md` →
  `9a84fe74f81799b87d8a649d25be3773ccbb9ae8c14dd9fcb5995159e0ab0b61`, equal to the
  `sha256` on the `v1.md` line of that run's `log.jsonl` (mission 1)
- `python3 checks/check_run.py runs/2026-12-03-weekly-report-1` →
  `PASS — 2026-12-03-weekly-report-1: complete run, final version passed every check.` (mission 1)
- the three-way comparison of `data/source_ledger.md` against `data/extract_practice_A.md`
  and `data/extract_practice_B.md`, and the monthly sums against the printed control
  totals 13,240 / 10,400 / 12,870 (mission 2)
- the reconciliation script over the real books (mission 4):

      import csv
      po={r['po_id']:r for r in csv.DictReader(open('company/purchase_orders.csv'))}
      rec={r['po_id']:r for r in csv.DictReader(open('company/goods_receipts.csv'))}
      inv=list(csv.DictReader(open('company/supplier_invoices.csv')))
      print('invoices',len(inv),'total billed',sum(int(r['total_billed_usd']) for r in inv),
            'PO control total',sum(int(po[r['po_id']]['total_cost_usd']) for r in inv))
      for r in inv:
          p,q=po[r['po_id']],rec[r['po_id']]
          if int(r['unit_cost_billed_usd'])!=int(p['unit_cost_usd']): print('COST',r['invoice_id'],r['po_id'],r['unit_cost_billed_usd'],p['unit_cost_usd'])
          if int(r['qty_billed'])!=int(q['qty_received']): print('QTY',r['invoice_id'],r['po_id'],r['qty_billed'],q['qty_received'])

  → `invoices 18 total billed 8159490 PO control total 8135490` (delta 24,000) and both
  mismatch lines on INV-3110 / PO-2081 (2,350 billed against 2,150 ordered; 120 billed
  against 100 received)
- `python3 checks/check_numbers.py tests/fixtures/good_report.md` → exit 0;
  on `tests/fixtures/bad_report.md` → exit 1 with
  `expenses.csv 2026-11 total_usd=2000000 — recompute gave 1806200` (mission 5)
- the agreement script over the two labeler sheets (mission 7):

      A={1:'p',2:'f',3:'p',4:'f',5:'p',6:'f',7:'p',8:'p',9:'f',10:'f'}
      B={1:'p',2:'f',3:'p',4:'f',5:'f',6:'p',7:'p',8:'f',9:'p',10:'f'}
      n=10; po=len([k for k in A if A[k]==B[k]])/n
      pa=sum(v=='p' for v in A.values())/n; pb=sum(v=='p' for v in B.values())/n
      pe=pa*pb+(1-pa)*(1-pb); print(po, pe, (po-pe)/(1-pe))

  → agreement 0.6, p_e 0.5, kappa 0.2; degraded S1 (command removed, re-graded fail on
  both sheets): only the S1 verdict moves, agreement stays 6 of 10, kappa about 0.17

Missions 2, 3 and 6 were solved by reading the practice files and writing the model
answers in `s06/` — one file per mission, named exactly as the EXERCISE demands.
Run the checker on this folder:

    python3 sessions/06-qc-and-evals/check_s06.py sessions/06-qc-and-evals/SOLUTION/s06
