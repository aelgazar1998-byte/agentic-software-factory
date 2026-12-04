# Brief of the partner-first-message line — 2026-12-03

## Task verbatim

First message to partner P-0017 "Premium Fitouts 61" — a distributor in Assiut, US market, status qualified (company/partners.csv).
First, the duplicate check: the email 619017@example.com is not in company/customers.csv — so this is a new lead, not a current customer.

This task comes from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer exactly as-is.

=== SKILL.md ===

---
name: partner-first-message
line: business development — first message to a partner: drafts only, and sending is the human's decision
---

# Partner first-message line (business development)

## Goal
A draft of a first-contact message to a potential partner: built on real data from the files, specific to this distributor/installer — **a draft only**. The factory sends nothing.

## Inputs
- `company/partners.csv` — the lead: type, market, status, notes.
- `company/customers.csv` — **the duplicate check first**: is this lead already a customer? (match on email/name).
- `company/products.csv` + `company/prices_us.csv` / `prices_uk.csv` — what we can say about the assortment (without leaking purchase prices).
- `company/tone.md` — the tone.

## Steps
1. The coordinator writes brief.md with the partner_id + a copy of acceptance.md in the folder.
2. **First** the `analyst` agent: a script computes whether the lead's email/name is in customers.csv; if it is → their order count and value (line `check: customers.csv C-0543 orders_count=19`), written into `numbers.md` — this is the strongest information in the message (it shows who is talking to whom).
3. The `writer` agent writes `v1.md`: a draft message of ≤ 120 words, an opening sentence built on a real fact, a clear offer, and one call to action. First line of the file: "Draft — do not send without human approval".
4. The four checks → check-v1.txt.
5. The `reviewer` agent → review-v1.md. On FAIL → v2.md (at most 3 rounds).
6. gate.md: **sending is the human's decision alone** — the factory has no sending channel at all.

## Accept
- The duplicate check ran before writing and its result is stated in the message or on a line above it (new lead / current customer).
- Every piece of information in the message carries `Source: company/<file>` — no claim without a source.
- No promise of a price, a discount, or wording outside the approved files.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (sending).


=== Acceptance criteria ===

# Acceptance criteria for the partner-first-message line — written before the work, counted after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items, from the output alone.

1. [reviewer] the first line of the file, verbatim: "Draft — do not send without human approval" — read from the output alone.
2. [auto] the duplicate check ran through a script before writing (the numbers script `calc_numbers.py` in the run folder) — the runner confirms the script exists and that the coordinator ran it with exit 0; the evidence is in auto-vN.txt.
3. [reviewer] the duplicate-check result is written in the output with a `check:` line if the lead turns out to be a current customer (example: `check: customers.csv C-0543 orders_count=19`) — read from the output alone.
4. [reviewer] if the lead turns out to be a current customer: the message treats them as a "current customer", not a "new lead" — and the number is cited with its source next to it — read and compare from the output alone.
5. [auto] every piece of information in the message carries `Source: company/<file>` — zero claims without a source: the `check_claims` check exits 0, recorded in check-vN.txt.
6. [reviewer] the message is ≤ 120 words and contains: an opening sentence built on a real fact, a clear offer, and one call to the next step — count and read from the output alone.
7. [reviewer] no promise of a price, discount, or timeline that is not written in the approved company/ files: any promise must carry, next to it in the text, a "Source:" line and a `check:` line — read from the output alone.
8. [reviewer] the tone follows `company/tone.md`: respectful, direct English sentences — no exaggeration and no lazy copy-forward template.
9. [reviewer] no sending tool and no trace of sending — the file is a draft only: read from the output alone (no send header, no recipient reply, and no trace of either inside the file).
10. [auto] no absolute path and no mention of any model — the runner scans the output with code and counts the matches into auto-vN.txt.
11. [auto] no file in `company/` is modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
12. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records its exit and result in the last auto file.
