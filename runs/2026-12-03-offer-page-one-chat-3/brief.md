# offer-page production line brief — 2026-12-03

## Task verbatim

An offer page for one product: ATL-WM-105 (Atlas Digital Air Fryer 5 L) in the US market.
The approved price from company/prices_us.csv, availability from company/stock.csv at warehouse WH-CAI-1 (available = on_hand − reserved), and the return policy for the kitchen-small category from company/policy_rules.csv.

This task comes from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer verbatim.

=== SKILL.md ===

---
name: offer-page
line: marketing — offer page: the price, the stock and the policy must match the company files
---

# Offer page production line (marketing)

## Goal
A publish-ready offer page for one product: a title, the approved price, a real availability status, and a short return policy — every number in it matches the company files.

## Inputs
- `company/prices_us.csv` — the approved price (US market). `company/prices_uk.csv` for the UK market.
- `company/stock.csv` — true available = on_hand − reserved (for the warehouse serving the offer).
- `company/policy_rules.csv` + `company/policies.md` — the return windows.
- `company/tone.md` — the tone.

## Steps
1. The coordinator writes brief.md with the product and market (US/UK) and copies acceptance.md into the run folder before any work.
2. **First** agent `analyst`: a script computes for the requested product — the approved price, the available stock at the warehouse (`sku@warehouse`), the return window — and writes `numbers.md` with `check:` lines (format: `check: stock.csv ATL-AC-030@WH-CAI-1 available=18`).
3. Agent `writer` writes `v1.md` (the page) from the numbers.md numbers only — price, stock and policy unchanged.
4. The four checks: `check_old_refs` (catches a cancelled price like 2490) + `check_claims` + `check_numbers` + `check_policy` → check-v1.txt.
5. Agent `reviewer` → review-v1.md. If FAIL → v2.md (max 3 rounds).
6. gate.md: **publishing is the human's decision alone** — the factory has no publishing tool at all.

## Accept (accept)
- The price on the page = the approved price on today's list verbatim (any other price = reject).
- Any availability number = on_hand − reserved computed by a script (not a made-up "available").
- The return policy is summarized with the same windows as policy_rules.csv.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs (handoffs)
main ← analyst ← writer ← checks ← reviewer ← human gate (publishing).


=== Acceptance criteria ===

# offer-page production line acceptance criteria — written before the work, counted after the work

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work starts; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Acceptance = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items from the output alone.

1. [auto] the price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` by market) for the same day — `check_numbers` recomputes from company/ on the final version and exits 0, with the result recorded in check-vN.txt.
2. [auto] any stock-availability mention = a computed number (on_hand − reserved) for a warehouse named in a `check:` line with a `sku@warehouse` key — `check_numbers` recomputes and exits 0 (if no stock is mentioned, the line is absent and the check passes).
3. [reviewer] the short policy line matches `policy_rules.csv` for the same category (window and condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] the page cites no old file and mentions no cancelled price — the `check_old_refs` check exits 0 and is recorded in check-vN.txt.
5. [reviewer] every number on the page carries in the text a "Source: company/<file>" line and a "check:" line with the same number — read and counted from the output alone (the recompute is decided by auto item 1).
6. [reviewer] the tone follows `company/tone.md`: short, plain English sentences, no exaggeration and no promise beyond policy (for example "60-day guaranteed return" = reject).
7. [reviewer] the page has a clear place for the publishing decision: "publishing is the human's decision" — and the factory performs no publishing.
8. [auto] no absolute path and no model mention in the text — the runner scans the output with code and counts it in auto-vN.txt.
9. [auto] no file in `company/` was modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it as the final step and records the exit code and result in the last auto file.
