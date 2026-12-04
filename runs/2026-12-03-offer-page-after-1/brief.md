# Brief of the offer-page line — 2026-12-03

## Task verbatim

An offer page for one product: ATL-WM-105 (Atlas Digital Air Fryer 5 L) in the US market.
The approved price from company/prices_us.csv, availability from company/stock.csv at warehouse WH-CAI-1 (available = on_hand − reserved), and the return policy for category kitchen-small from company/policy_rules.csv.
Number rule for the writer: every number on the page — in the title, the product line and any date — must carry in the text "Source: company/<file>" and a "check:" line with the same number; a number without both is removed from the page. A correct title: "Atlas Digital Air Fryer — the price is $2990" (2990 has a source from prices_us.csv and a check line). A wrong title: "Atlas Digital Air Fryer 5 L" (the number 5 has no source and no check line in company/ — it is removed).

This task comes from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer as-is, verbatim.

=== SKILL.md ===

---
name: offer-page
line: marketing — offer page: the price, the stock and the policy must match the company files
---

# The offer-page line (marketing)

## Goal
An offer page ready to publish for one product: a title, an approved price, real availability, and a short return policy — every number in it matches the company files.

## Inputs
- `company/prices_us.csv` — the approved price (US market). `company/prices_uk.csv` for the UK market.
- `company/stock.csv` — true available = on_hand − reserved (for the warehouse serving the offer).
- `company/policy_rules.csv` + `company/policies.md` — return windows.
- `company/tone.md` — the tone.

## Steps
1. The coordinator writes brief.md with the product and the market (US/UK) and copies acceptance.md into the run folder before any work.
2. **First** agent `analyst`: a script that computes for the requested product — the approved price, the available stock at the warehouse (`sku@warehouse`), the return window — and writes `numbers.md` with `check:` lines (format: `check: stock.csv ATL-AC-030@WH-CAI-1 available=18`).
3. agent `writer` writes `v1.md` (the page) from the numbers.md numbers only — the price, the stock and the policy unchanged.
4. The four checks: `check_old_refs` (catches a cancelled price like 2490) + `check_claims` + `check_numbers` + `check_policy` → check-v1.txt.
5. agent `reviewer` → review-v1.md. On FAIL → v2.md (at most 3 rounds).
6. gate.md: **publishing is the human's decision alone** — the factory has no publishing tool at all.

## Accept
- The price on the page = today's approved price on the list, verbatim (any other price = reject).
- Any availability number = on_hand − reserved computed by a script (not "available" from the head).
- And the return policy is summarized with the same windows as policy_rules.csv.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (publishing).


=== Acceptance criteria ===

# Acceptance criteria for the offer-page line — written before the work, judged after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before it starts; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Acceptance = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only [reviewer] items, from the output alone.

1. [auto] The price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` by market) for the same day — `check_numbers` recomputes it from company/ against the final version and it exits 0, and the result is recorded in check-vN.txt.
2. [auto] Any stock availability mention = a computed number (on_hand − reserved) for a warehouse named in a `check:` line with the key `sku@warehouse` — `check_numbers` recomputes it and it exits 0 (if no stock is mentioned, the line is absent and the check passes).
3. [reviewer] The short policy line matches `policy_rules.csv` for the same category (window and condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] The page cites no old file and mentions no cancelled price — a `check_old_refs` exit 0 recorded in check-vN.txt.
5. [reviewer] Every number on the page carries in the text "Source: company/<file>" and a "check:" line with the same number — and "every number" includes the title numbers, the product line and any written date, with no exception; a number with no source and no check line is removed from the page, not left in — read and judged from the output alone (the recompute is settled by auto item 1).
6. [reviewer] The tone follows `company/tone.md`: short, direct English sentences, no exaggeration and no promise beyond policy (for example "60-day guaranteed return" = reject).
7. [reviewer] The page has a clear place for the publishing decision: "publishing is the human's decision" — and the factory performs no publishing.
8. [auto] No absolute path and no model name in the text — the runner scans the output with code and the count is in auto-vN.txt.
9. [auto] No modification of any file in `company/` — the runner measures the sha256 of every company/ file before and after the run and they must match, and the comparison is recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records its exit and result in the last auto file.
