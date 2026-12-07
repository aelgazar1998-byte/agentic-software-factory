# Session 01 exercise — repo missions

The full lesson: your course page for session 01 (study notes + script). Here are the repo missions only — a script scores them, not guesswork, and every number comes out of a company file under `company/` (a fictional training company). Deliverable files go in the `s01` folder next to the repo.

## Mission 2 — idea 1: the price gap is not a loss
**Inputs:** `company/orders.csv` and `company/prices_us.csv`, and the product ATL-WM-105. The second file has it at 2,990 from 2026-11-01.
**Do this:** in Claude Code ask: "Write a script that counts the ATL-WM-105 orders from 2026-11-01 (that day included) that sold at a price different from the current price, and computes the gap. Run it and show me the output." Then write two sentences: why this gap is not a loss, and what the real loss is with the math. Find the unit cost in `company/products.csv` (the ATL-WM-105 row, the unit_cost_usd column), and compute the real loss: (cost − 2,490) × 640.
**Deliverable:** `s01/t02-price-gap.md`: the script output, the equation, and the two sentences.
**Answer standard:** the count is 640. The per-unit gap is 500. The total gap is 500 × 640 = 320,000. Unit cost is 2,600 from products.csv, the gap is 2,600 − 2,490 = 110, and the real loss is 110 × 640 = 70,400 USD, same as the lesson. The first sentence says fewer people would have bought at the right price.

## Mission 4 — idea 2: watch a factory run on a chain
**Inputs:** the weekly-report line. The line file `factory/skills/weekly-report/SKILL.md`.
**Do this:** (1) read the steps in SKILL.md. (2) in Claude Code run `/run-line weekly-report`. If it asks about the period, pick a month that exists in `company/finance/month_close.csv`. (3) when it finishes run `/check` on the run folder. (4) open `log.jsonl` in the run folder, and write down the handoffs: who delivered what to whom.
**Deliverable:** `s01/t04-handoffs.md`: a table from log.jsonl, and under it one line per handoff: "would a human have done it? yes or no".
**Answer standard:** a new folder `runs/<date>-weekly-report-<n>` exists. The `/check` result on it is PASS. The table has at least 5 handoffs taken from the actual lines, not from SKILL.md. And it shows the analyst works before the writer, and the gate comes last.

## Mission 5 — idea 3: true available
**Inputs:** `company/stock.csv` and `company/index.json`.
**Do this:** ask Claude Code for a script: (1) the true available for ATL-AC-030 in every warehouse = on_hand − reserved. (2) how many rows in stock.csv have an available value not equal to on_hand − reserved. (3) how many files in index.json have status old, and write their names exactly as written. Then compute: if the sales assistant confirms a company order for 40 units from the Cairo warehouse, how short is it?
**Deliverable:** `s01/t05-door.md`.
**Answer standard:** Cairo 18, Alexandria 95, Riyadh 23. One wrong row, it is ATL-AC-030 in Cairo. 3 old files, with their names. And the shortage is 40 - 18 = 22. And the last sentence: one approved file that every assistant reads from.

## Mission 7 — idea 4: watch a rejection
**Inputs:** the offer-page line, and the old-price trap.
**Do this:** in Claude Code run `/run-planted offer-page old-price`. Open the run folder that got created. Find the file that says the error was rejected, and copy the rejection reason verbatim.
**Deliverable:** `s01/t07-rejection.md`: who rejected it (a scripted check or the reviewer), the rejection reason verbatim, and one sentence: why the executor must not judge its own work.
**Answer standard:** a folder `runs/<date>-offer-page-planted` exists. The rejection reason is copied verbatim from a file inside the folder, not from your memory. The sentence says the executor sees what it wants to see, or that the meaning of "done", written wrong, can be gamed.

## Mission 9 — idea 5: the gate in your hands
**Inputs:** the run folder of mission 4.
**Do this:** in Claude Code run `/gate` on that folder. It will show the output, the review, the risks, and ask you. Answer "no, this is training". No publishing or sending of any kind. Then open `check-v1.txt` in the same folder and classify: what was checked by rule, and what the reviewer read.
**Deliverable:** `s01/t09-gate.md`.
**Answer standard:** `gate.md` in the folder holds the last lines: the date, your decision verbatim, and who approved. Compare `ls -lt` of the work folder before and after `/gate`: no new file outside business-factory. And your classification has two columns, and each column has at least one item from the actual file.

## Mission 11 — idea 6: pay for the difficulty
**Inputs:** `factory/agents/routing.md`, and the three lines `weekly-report`, `offer-page`, `return-decision` (each has a SKILL.md under `factory/skills/`).
**Do this:** (1) copy the difficulty table from `routing.md` exactly as written. (2) classify each of the three lines with it: one tier per line, and one line of why (what kind of work the line does). (3) find the money rule in `routing.md` — the amount above which work always goes to the strong tier with a human follow-up — and write what it means for the return-decision line. (4) ask Claude Code for a script that lists the agent files in `factory/agents/` and prints their names, and paste its output.
**Deliverable:** `s01/t11-routing.md`: the table, the three classifications with the why, the money rule and its meaning for return-decision, and the agent names from the script output.
**Answer standard:** the three levels are easy, medium, hard and the three tiers are cheap, mid, strong. The cap is 3,000 USD. return-decision is the strong tier (a refund decision) with a human following up. weekly-report is pulling numbers from files (cheap tier for the analyst part), offer-page is a draft with ready numbers (mid tier). The six agent names come out of the script: analyst, brief-check, reviewer, routing, tester, writer.

## Commands used from the repo
All of them are in `factory/commands`: `/run-line` (mission 4) · `/check` (mission 4) · `/run-planted` (mission 7) · `/gate` (mission 9). Missions 2, 5 and 11 need no command: ask for a script and read its output.

## Before you deliver
- Every mission has one file with the name written above.
- Every number in the repo comes out of a script you ran, not from your head.
