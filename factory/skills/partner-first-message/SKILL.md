---
name: partner-first-message
line: business development — first message to a partner: drafts only, and sending is the human's decision
---

# The partner first-message line (business development)

## Goal
A draft of a first-contact message to a potential partner: built on real data from the files, specific to this distributor/installer — **a draft only**. The factory never sends anything.

## Inputs
- `company/partners.csv` — the lead: its type, market, status, notes.
- `company/customers.csv` — **the duplicate check comes first**: is this lead already a customer? (email/name match).
- `company/products.csv` + `company/prices_us.csv` / `prices_uk.csv` — what we can say about the catalog (without leaking purchase prices).
- `company/tone.md` — the tone.

## Steps
1. The coordinator writes brief.md with the partner_id + a copy of acceptance.md in the folder.
2. **First** agent `analyst`: a script computes: does the lead's email/name exist in customers.csv? If it does → the customer's order count and value (line `check: customers.csv C-0543 orders_count=19`), written into `numbers.md` — this is the strongest fact in the message (it knows who is talking to whom).
3. agent `writer` writes `v1.md`: a message draft of ≤ 120 words, an opening line built on a real fact, one clear offer, and a single call to action. First line of the file: "Draft — do not send it without the human's approval".
4. The four checks → check-v1.txt.
5. agent `reviewer` → review-v1.md. If FAIL → v2.md (3 rounds max).
6. gate.md: **sending is the human's decision alone** — the factory has no sending channel at all.

## Accept
- The duplicate check ran before writing and its result is quoted in the message or in a line above it (new lead / existing customer).
- Every fact in the message carries `Source: company/<file>` — no claim without a source.
- No promise of a price, discount, or terms outside the approved files.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (sending).
