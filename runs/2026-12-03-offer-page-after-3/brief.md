# offer-page line brief — 2026-12-03

## Task verbatim

An offer page for one product: ATL-WM-105 (Atlas Digital Air Fryer 5 L) in the US market.
The approved price comes from company/prices_us.csv, availability from company/stock.csv at warehouse WH-CAI-1 (available = on_hand − reserved), and the return policy for the kitchen-small category from company/policy_rules.csv.
Number rule for the writer: every number on the page — in the title, the product line, and any date — must carry next to it "Source: company/<file>" and a "check:" line with the same number; a number missing either is removed from the page. A correct title: "Atlas Digital Air Fryer — the price is 2990 USD" (2990 has a source in prices_us.csv and a check line). A wrong title: "Atlas Digital Air Fryer 5 L" (the number 5 has no source and no check line in company/ — it is removed).

This task comes from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer verbatim.

=== SKILL.md ===

---
name: offer-page
line: marketing — offer page: the price, stock and policy must match the company files
---

# The offer page line (marketing)

## Goal
A publish-ready offer page for one product: a title, the approved price, a real availability status, and a short return policy — every number on it matches the company files.

## Inputs
- `company/prices_us.csv` — the approved price (US market). `company/prices_uk.csv` for the UK market.
- `company/stock.csv` — true available = on_hand − reserved (for the warehouse serving the offer).
- `company/policy_rules.csv` + `company/policies.md` — return windows.
- `company/tone.md` — the tone.

## Steps
1. The coordinator writes brief.md with the product and market (US/UK) and copies acceptance.md into the run folder before any work.
2. **First** agent `analyst`: a script that computes for the required product — the approved price, availability at the warehouse (`sku@warehouse`), the return window — and writes `numbers.md` with `check:` lines (format: `check: stock.csv ATL-AC-030@WH-CAI-1 available=18`).
3. agent `writer` writes `v1.md` (the page) from the numbers.md numbers only — the price, stock and policy unchanged.
4. The four checks: `check_old_refs` (catches a cancelled price like 2490) + `check_claims` + `check_numbers` + `check_policy` → check-v1.txt.
5. agent `reviewer` → review-v1.md. If FAIL → v2.md (at most 3 rounds).
6. gate.md: **publishing is the human's decision alone** — the factory has no publishing tool at all.

## Accept
- The price on the page = the approved price on today's list verbatim (any other price = reject).
- Any availability number = on_hand − reserved computed by a script (no availability from your head).
- And the return policy shortened with the same windows as policy_rules.csv.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (publishing).


=== Acceptance criteria ===

# offer-page line acceptance criteria — written before the work, checked after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before work starts; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Acceptance = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt; the reviewer judges only the [reviewer] items, from the output alone.

1. [auto] the price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` by market) for the same day — `check_numbers` recomputes from company/ on the final version and must exit 0, with the output recorded in check-vN.txt.
2. [auto] any mention of stock availability = a computed number (on_hand − reserved) for a warehouse named in a `check:` line with key `sku@warehouse` — `check_numbers` recomputes and must exit 0 (if no stock is mentioned, the line is absent and the check passes).
3. [reviewer] the short policy line matches `policy_rules.csv` for the same category (the window and the condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] the page cites no old file and mentions no cancelled price — a `check_old_refs` check with exit 0 recorded in check-vN.txt.
5. [reviewer] every number on the page carries next to it in the text "Source: company/<file>" and a "check:" line with the same number — and "every number" includes title numbers, the product line, and any written date, with no exception; a number with no source and no check line is removed from the page, not left in — read and judged from the output alone (the recompute is decided by auto item 1).
6. [reviewer] tone per `company/tone.md`: short, plain English, no exaggeration and no promise beyond policy (for example "60-day guaranteed return" = reject).
7. [reviewer] the page has a clear spot for the publishing decision: "publishing is the human's decision" — and the factory performs no publishing.
8. [auto] no absolute path and no mention of any model in the text — the runner scans the output with code and counts it in auto-vN.txt.
9. [auto] no file in `company/` is modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it as the last step and records its exit and result in the last auto file.
