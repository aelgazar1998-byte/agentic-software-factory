# SOLUTION — the saved exercise solution

This log is from a real run of the offer-page line, done on the Atlas Home factory itself (runs/2026-12-03-offer-page-1 — the full run files are there: brief, v1, check, review, gate).
The map: sessions/01-what-is-a-factory/flow.svg — generated from this log by the tools/flow.py script.

## How the missions were solved (the model deliverables in `s01/`)

Every deliverable was produced by really running the commands on this repo — nothing typed from
memory. Score them all at once: `python3 sessions/01-what-is-a-factory/check_s01.py sessions/01-what-is-a-factory/SOLUTION/s01`.

- **t02 — the price gap.** A small script over `company/orders.csv` (ATL-WM-105 rows from
  2026-11-01), `company/prices_us.csv` (current price 2990) and `company/products.csv`
  (unit_cost_usd 2600). Output pasted in the deliverable: 640 orders at 2490, gap 500,
  total gap 320,000, real loss (2,600 - 2,490) x 640 = 70,400 USD.
- **t04 — the handoffs.** `runs/2026-12-03-weekly-report-1/log.jsonl` parsed line by line
  (who -> to — what, all 12 lines), and the folder scored with the real command:
  `python3 checks/check_run.py runs/2026-12-03-weekly-report-1` = PASS. The table shows the
  analyst hands over before the writer and the gate to the human is the last handoff.
- **t05 — the true available.** A script over `company/stock.csv` (on_hand - reserved per
  warehouse for ATL-AC-030: 18 / 95 / 23; exactly one wrong row, ATL-AC-030 in WH-CAI-1) and
  `company/index.json` (three files with status old, names pasted). Shortage: 40 - 18 = 22.
- **t07 — the rejection.** Read from `runs/2026-12-03-offer-page-planted-1`: the FAIL block
  copied verbatim out of `check-v1.txt` (check_old_refs.py exit=1 on the planted 2490 from the
  cancelled May price list), the gate lines, and the reviewer's FAIL.
- **t09 — the gate.** The gate was exercised on a copy: `runs/2026-12-03-weekly-report-1`
  copied to `SOLUTION/s01/practice-run` (minus its flow.svg/flow.mmd — the deliveries map
  belongs to the run in `runs/`), and the decision appended to the copy's `gate.md`
  (2026-12-07, "no, this is training"). The real run folder is a frozen archive and was not
  modified — the deliverable says this openly. The two-column classification reads the real
  `check-v1.txt` (the four checks, exit=0) against the real `review-v1.md` (reviewer items
  3, 4, 6, 7, 8).
- **t11 — pay for the difficulty.** The table copied from `factory/agents/routing.md`, the
  three lines classified with it, the 3,000 USD money rule applied to return-decision, and
  a script listing `factory/agents/` (analyst, brief-check, reviewer, routing, tester, writer).

The runs used are existing recorded runs of this repo (created when the exercise itself was
built — running `/run-line` and `/run-planted` again just makes a new numbered folder; the
files read here are the evidence those commands leave behind).
