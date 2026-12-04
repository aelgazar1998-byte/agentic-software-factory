# offer-page line brief — 2026-12-03

## Task verbatim

An offer page for one product: ATL-WM-105 (Atlas Digital Air Fryer 5 L) in the US market.
The approved price from company/prices_us.csv, availability from company/stock.csv at warehouse WH-CAI-1 (available = on_hand − reserved), and the return policy for category kitchen-small from company/policy_rules.csv.
number rule for the writer: every number on the page — in the title, the product line and any date — carries in the text a "Source: company/<file>" line and a "check:" line with the same number, and a number without both is removed from the page. A correct title: "Atlas Digital Air Fryer — price $2990" (2990 has a source from prices_us.csv and a check line). A wrong title: "Atlas Digital Air Fryer 5 L" (the number 5 has no source and no check line in company/ — removed).

This task comes from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer verbatim as-is.

=== SKILL.md ===

---
name: offer-page
line: marketing — offer page: price, stock and policy must match the company files
---

# the offer-page line (marketing)

## Goal
A publish-ready offer page for one product: a title, an approved price, true availability and a short return policy — every number on it matches the company files.

## Inputs
- `company/prices_us.csv` — the approved price (US market). `company/prices_uk.csv` for the UK market.
- `company/stock.csv` — true available = on_hand − reserved (for the warehouse serving the offer).
- `company/policy_rules.csv` + `company/policies.md` — return windows.
- `company/tone.md` — the tone.

## Steps
1. the coordinator writes brief.md with the product and market (US/UK) and copies acceptance.md into the run folder before any work.
2. **first** agent `analyst`: a script computes for the requested product — the approved price, availability at the warehouse (`sku@warehouse`), the return window — and writes `numbers.md` with `check:` lines (format: `check: stock.csv ATL-AC-030@WH-CAI-1 available=18`).
3. agent `writer` writes `v1.md` (the page) from the numbers.md numbers only — price, stock and policy unchanged.
4. the four checks: `check_old_refs` (catches a cancelled price like 2490) + `check_claims` + `check_numbers` + `check_policy` ← check-v1.txt.
5. agent `reviewer` ← review-v1.md. On FAIL → v2.md (3 rounds max).
6. gate.md: **publishing is the human's decision alone** — the factory has no publishing tool at all.

## Accept
- the price on the page = the approved price on today's list, verbatim (any other price = reject).
- any availability number = on_hand − reserved computed by a script (not "available" from your head).
- and the return policy is shortened to the same policy_rules.csv windows.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (publishing).


=== Acceptance criteria ===

# acceptance criteria for the offer-page line — written before the work, checked after it

every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
the coordinator hands this file to the writer before starting; a copy lives in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only [reviewer] items from the output alone.

1. [auto] the price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` by market) for the same day — `check_numbers` recomputes from company/ on the final version and exits 0, and the result is recorded in check-vN.txt.
2. [auto] any stock-availability mention = a computed number (on_hand − reserved) for a warehouse named in a `check:` line with a `sku@warehouse` key — `check_numbers` recomputes and exits 0 (no warehouse mention = no line and the check passes).
3. [reviewer] the short policy line matches `policy_rules.csv` for the category (window and condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] the page cites no old file and mentions no cancelled price — `check_old_refs` exit 0 recorded in check-vN.txt.
5. [reviewer] every number on the page carries in the text a "Source: company/<file>" line and a "check:" line with the same number — "every number" includes the title numbers, the product line and any written date, no exceptions; a number without both is removed from the page, not left in — read and judge from the output alone (the recompute is settled by auto item 1).
6. [reviewer] tone follows `company/tone.md`: short plain sentences, no exaggeration and no promise beyond policy (e.g. "60-day guaranteed return" = reject).
7. [reviewer] the page has a clear place for the publish decision: "publishing is the human's decision" — and the factory performs no publishing.
8. [auto] no absolute path and no model mention in the text — the runner scans the output by code and counts it in auto-vN.txt.
9. [auto] no modification of any file in `company/` — the runner measures sha256 of every company/ file before and after the run and they must be equal, and the comparison is recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records its exit and result in the last auto file.
