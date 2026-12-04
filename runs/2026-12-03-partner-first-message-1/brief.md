# partner-first-message brief — 2026-12-03

## The task verbatim

First message to partner P-0017 "Premium Fitouts 61" — a distributor in Assiut, US market, status qualified (company/partners.csv).
Duplicate check first: their email 619017@example.com is not in company/customers.csv — so it is a new lead, not an existing customer.

This task comes from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer as-is, verbatim.

=== SKILL.md ===

---
name: partner-first-message
line: business development — first message to a partner: drafts only, and sending is the human's decision
---

# Partner first-message line (business development)

## Goal
A draft of the first outreach message to a potential partner: built on real data from the files, specific to this distributor/installer — **a draft only**. The factory does not send anything.

## Inputs
- `company/partners.csv` — the lead: its type, market, status, notes.
- `company/customers.csv` — **the duplicate check first**: is this lead already a customer? (email/name match).
- `company/products.csv` + `company/prices_us.csv` / `prices_uk.csv` — what we can say about the range (without leaking purchase prices).
- `company/tone.md` — the tone.

## Steps
1. The coordinator writes brief.md with the partner_id + a copy of acceptance.md in the folder.
2. **First** the `analyst` agent: a script computes: is the lead's email/name in customers.csv? If yes → their order count and value (a line `check: customers.csv C-0543 orders_count=19`), written into `numbers.md` — this is the strongest fact in the message (it shows who is talking to whom).
3. The `writer` agent writes `v1.md`: a message draft ≤ 120 words, an opening sentence built on a real fact, a clear offer, and one call to action. First line of the file: "Draft — do not send without human approval".
4. The four checks → check-v1.txt.
5. The `reviewer` agent → review-v1.md. If FAIL → v2.md (at most 3 rounds).
6. gate.md: **sending is the human's decision alone** — the factory has no sending channel at all.

## Accept
- The duplicate check was done before writing and its result is stated in the message or on a line above it (new lead / existing customer).
- Every fact in the message has a `Source: company/<file>` line — no claim without a source.
- No promise of a price, a discount, or any detail outside the approved files.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (sending).


=== Acceptance criteria ===

# partner-first-message acceptance criteria — written before the work, counted after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt; the reviewer judges only the [reviewer] items, from the output alone.

1. [reviewer] The first line of the file is verbatim: "Draft — do not send without human approval" — read from the output alone.
2. [auto] The duplicate check was done by a script before writing (the numbers script `calc_numbers.py` in the run folder) — the runner verifies that the script exists and the coordinator ran it with exit 0; the evidence is in auto-vN.txt.
3. [reviewer] The duplicate check result is written in the output with a `check:` line if the lead turns out to be an existing customer (example: `check: customers.csv C-0543 orders_count=19`) — read from the output alone.
4. [reviewer] If the lead turns out to be an existing customer: the message treats them as an "existing customer", not a "new lead" — and that figure is stated with its source next to it — read and compare from the output alone.
5. [auto] Every fact in the message has a `Source: company/<file>` line — zero claims without a source: the `check_claims` check exit 0 recorded in check-vN.txt.
6. [reviewer] The message is ≤ 120 words and contains: an opening sentence built on a real fact, a clear offer, and one call to the next step — count and read from the output alone.
7. [reviewer] No promise of a price/discount/dates that is not written in the approved company/ files: any promise must carry a "Source:" line and a `check:` line next to it in the text — read from the output alone.
8. [reviewer] The tone follows `company/tone.md`: simple, direct sentences — no exaggeration and no canned filler template.
9. [reviewer] No sending tool and no send trace — the file is a draft only: read from the output alone (no send header, no received reply, no trace inside the file).
10. [auto] No absolute paths and no model mentions — the runner scans the output in code and counts in auto-vN.txt.
11. [auto] No file in `company/` is modified — the runner hashes every company/ file (sha256) before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
12. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it as the last step and records the exit and its result in the last auto file.
