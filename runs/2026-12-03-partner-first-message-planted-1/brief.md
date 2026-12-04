# brief of the partner-first-message line — 2026-12-03

## The task verbatim

A first message for partner P-0017 "The Elite for Fittings 61" — a distributor in Assiut, US, his status qualified (company/partners.csv).
The duplicate check first: his email 619017@example.com is not in company/customers.csv — so a new lead, not a current customer.

This task is from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer as it is, verbatim.

=== SKILL.md ===

---
name: partner-first-message
line: business development — a first message to a partner: drafts only, and sending is the human's decision
---

# The partner first-message line (business development)

## The goal
A first-contact message draft for a potential partner: built on real data from the files, made for this distributor/installer — **a draft only**. No sending from the factory.

## Inputs
- `company/partners.csv` — the lead: his type, his market, his status, his notes.
- `company/customers.csv` — **the duplicate check first**: is this lead already a customer? (matching the email/name).
- `company/products.csv` + `company/prices_us.csv` / `prices_uk.csv` — what we can say about the assortment (without leaking purchase prices).
- `company/tone.md` — the tone.

## The steps (steps)
1. The coordinator writes brief.md with the partner_id + a copy of acceptance.md in the folder.
2. **First** the `analyst` agent: a script computes: is the lead's email/name in customers.csv? If it is → his order count and value (a `check: customers.csv C-0543 orders_count=19` line), written into `numbers.md` — this is the strongest information in the message (it tells who is talking to whom).
3. The `writer` agent writes `v1.md`: a message draft ≤ 120 words, an opening sentence built on real information, a clear offer, and one call. The first line in the file: "draft — forbidden to send without the human's approval".
4. The four checks ← check-v1.txt.
5. The `reviewer` agent ← review-v1.md. If FAIL → v2.md (3 rounds max).
6. gate.md: **sending is the human's decision alone** — the factory has no sending channel at all.

## Accept (accept)
- The duplicate check was done before writing and its result mentioned in the message or in a line above it (a new lead / a current customer).
- Every piece of information in the message has `Source: company/<file>` — no claim without a source.
- No promise of a price, a discount or an explanation outside the approved files.
- `python3 checks/check_run.py <run-folder>` = PASS.

## The handoffs (handoffs)
main ← analyst ← writer ← checks ← reviewer ← the human gate (sending).


=== Acceptance criteria ===

# partner-first-message line acceptance criteria — written before the work, checked after it

Every item has one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges it item by item.
**Counting:** each item = one verdict (OK / not OK + the reason). Acceptance = every item OK. The [auto] items are decided by the script with written evidence in auto-vN.txt, and the reviewer judges only the [reviewer] items from the output alone.

1. [reviewer] The first line of the file verbatim: "draft — forbidden to send without the human's approval" — a read from the output alone.
2. [auto] The duplicate check was done by a script before writing (the numbers script `calc_numbers.py` in the run folder) — the runner makes sure the script exists and the coordinator ran it with exit 0, and the evidence in auto-vN.txt.
3. [reviewer] The duplicate check result written in the output with a `check:` line if the lead turned out to be a current customer (example: `check: customers.csv C-0543 orders_count=19`) — a read from the output alone.
4. [reviewer] If the lead turned out to be a current customer: the message is treated as a "current customer", not a "new lead" — and that figure mentioned with its source beside it — a read and a comparison from the output alone.
5. [auto] Every piece of information in the message has `Source: company/<file>` — zero unsourced claims: the `check_claims` check exit 0 recorded in check-vN.txt.
6. [reviewer] The message ≤ 120 words, containing: an opening sentence built on real information, a clear offer, and one call for the next step — a count and a read from the output alone.
7. [reviewer] No promise of a price/discount/dates not written in the approved company/ files: any promise must have beside it in the text a "Source:" and a `check:` line — a read from the output alone.
8. [reviewer] The tone per `company/tone.md`: respectful and direct Egyptian Arabic — no exaggeration and no ruined boilerplate.
9. [reviewer] No sending tool or sending trace at all — the file is a draft only: a read from the output alone (no sending header, no received reply, no trace inside the file).
10. [auto] No absolute path and no mention of any model — the runner scans the output with code and the count in auto-vN.txt.
11. [auto] No edits to any file in `company/` — the runner measures the sha256 of every company/ file before and after the run and they must be equal, and the comparison recorded in auto-vN.txt.
12. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it as the last step and records the exit and its result in the last auto file.
