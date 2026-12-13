# t11 — this repo itself is a synthetic-data pipeline

The practice company Atlas Home is synthetic data. Its maker follows the same anatomy the
study layer teaches: seeds → generator → validators → judge → retry, with a drop rule.

## The script output

```
python3 -c "import json;a=json.load(open('answers.json'));print('planted problems:', len(a['problems']));[print(' ', k) for k in sorted(a['problems'])];print('generated_by:', a['generated_by'])"
```

```
planted problems: 7
  campaign_roas4_loses_after_returns_shipping
  month_close_mixed_market
  old_price_on_page
  partner_lead_already_customer
  stock_shown_available_but_reserved
  supplier_invoice_not_matching_po_receipt
  support_promise_against_return_policy
generated_by: tools/make_company.py — seed=20261203 — answers recomputed from the same data in company/, never hand-written
```

## The six components, mapped

| Component | In this repo |
|---|---|
| seeds + metadata | `tools/make_company.py` generates from one seed — the header says: "Same seed = same files byte for byte"; `answers.json` records the metadata (`generated_by: ... seed=20261203 ...`) |
| generator | `tools/make_company.py` writes the whole `company/` — 401 products, 6000 orders, 1800 customers, 120 employees |
| validators | `checks/check_numbers.py` recomputes every cell from the raw files instead of trusting it (`--company` mode exits 1 on the planted cells); `checks/check_index.py`, `checks/check_old_refs.py`, `checks/check_claims.py` guard the rest |
| judge | `factory/agents/reviewer.md` — the independent reviewer, one verdict per acceptance item, PASS/FAIL |
| retry | `runs/<folder>/log.jsonl` records an `attempts` field on every delivery (the saved line: `"attempts": 1` in `runs/2026-12-03-weekly-report-1/log.jsonl`) — the runner's count of redos per role |
| drop / keep | the planted problems stay in place on purpose: the archive keeps them as the evidence that the checks work (a planted run is a rejection reel, never repaired), and quality is enforced by recompute, not trust — "answers recomputed from the same data in company/, never hand-written" |

## The study-layer lesson, proven here

"If the task is harder than the model can do, it loses correctness and diversity — so break
the task into simpler pieces." make_company does exactly that: it does not ask one prompt to
imagine a company; it builds the data rule by rule and file by file, and every rule gets a
mechanical validator. And the anti-collapse rule is visible in the seed line: the same seed
reproduces the same files byte for byte, so the synthetic data never drifts away from its
recorded answers.
