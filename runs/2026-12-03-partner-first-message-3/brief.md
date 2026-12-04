# partner-first-message line brief — 2026-12-03

## Task verbatim

First message to partner P-0017 "Premium Fitouts 61" — a distributor in Assiut, US market, status qualified (company/partners.csv).
Duplicate check first: their email 619017@example.com is not in company/customers.csv — so this is a new lead, not an existing customer.

This task comes from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer verbatim.

=== SKILL.md ===

---
name: partner-first-message
line: business development — first message to a partner: drafts only, and sending is the human's decision
---

# Partner first-message line (business development)

## Goal
A draft of a first-contact message to a potential partner: built on real data from the files, specific to this distributor/installer — **a draft only**. The factory never sends.

## Inputs
- `company/partners.csv` — the lead: its type, its market, its status, its notes.
- `company/customers.csv` — **duplicate check first**: is this lead already a customer? (email/name match).
- `company/products.csv` + `company/prices_us.csv` / `prices_uk.csv` — what we can say about the assortment (without leaking purchase prices).
- `company/tone.md` — the tone.

## Steps
1. The coordinator writes brief.md with the partner_id plus a copy of acceptance.md in the folder.
2. **First** agent `analyst`: a script computes: is the lead's email/name in customers.csv? If yes → their order count and value (a line `check: customers.csv C-0543 orders_count=19`), written into `numbers.md` — the strongest fact in the message (it knows who is talking to whom).
3. Agent `writer` writes `v1.md`: a message draft ≤ 120 words, an opening line built on a real fact, a clear offer, and one call to action. First line of the file: "Draft — sending it without human approval is forbidden".
4. The four checks ← check-v1.txt.
5. Agent `reviewer` ← review-v1.md. On FAIL → v2.md (max 3 rounds).
6. gate.md: **sending is the human's decision alone** — the factory has no sending channel at all.

## Accept
- The duplicate check ran before writing and its result is stated in the message or on a line above it (new lead / existing customer).
- Every fact in the message carries a `Source: company/<file>` line — no claim without a source.
- No promise of a price or a discount or anything outside the approved files.
- `python3 checks/check_run.py <run folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (sending).


=== Acceptance criteria ===

# Acceptance criteria for the partner-first-message line — written before the work, counted after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items, from the output alone.

1. [reviewer] the first line of the file, verbatim: "Draft — sending it without human approval is forbidden" — read from the output alone.
2. [auto] the duplicate check ran as a script before writing (the numbers script `calc_numbers.py` in the run folder) — the runner verifies the script exists and that the coordinator ran it with exit 0, evidence in auto-vN.txt.
3. [reviewer] the duplicate-check result is written in the output with a `check:` line if the lead turned out to be an existing customer (example: `check: customers.csv C-0543 orders_count=19`) — read from the output alone.
4. [reviewer] if the lead turned out to be an existing customer: the message treats them as an "existing customer", not a "new lead" — and the number is stated with its source next to it — read and compare from the output alone.
5. [auto] every fact in the message has a `Source: company/<file>` line — zero claims without a source: the `check_claims` check exits 0, recorded in check-vN.txt.
6. [reviewer] the message is ≤ 120 words and has: an opening line built on a real fact, a clear offer, and one call to action for the next step — count and read from the output alone.
7. [reviewer] no promise of a price/discount/dates that is not written in the approved company/ files: any promise must carry a "Source:" line and a `check:` line next to it in the text — read from the output alone.
8. [reviewer] the tone follows `company/tone.md`: simple, direct, respectful sentences — no exaggeration and no worn-out boilerplate.
9. [reviewer] no sending tool and no send trace — the file is a draft only: read from the output alone (no send header, no received reply, no trace inside the file).
10. [auto] no absolute path and no model mention — the runner scans the output in code and counts in auto-vN.txt.
11. [auto] no file in `company/` is modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
12. [auto] `python3 checks/check_run.py <run folder>` as the last move = PASS — the runner runs it as the last move and records its exit and result in the last auto file.
