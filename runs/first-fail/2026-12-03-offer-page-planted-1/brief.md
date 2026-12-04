# offer-page brief — 2026-12-03

The task verbatim from SKILL.md, with the acceptance criteria in a copy beside it in acceptance.md.

---
name: offer-page
line: marketing — offer page: price, stock and policy must match the company files
---

# Offer page line (marketing)

## Goal
A publish-ready offer page for one product: a title, an approved price, true availability, and a short return policy — every number on it matches the company files.

## Inputs
- `company/prices_us.csv` — the approved price (US market). `company/prices_uk.csv` for the UK market.
- `company/stock.csv` — true available = on_hand − reserved (for the warehouse serving the offer).
- `company/policy_rules.csv` + `company/policies.md` — return windows.
- `company/tone.md` — the tone.

## Steps
1. the coordinator writes brief.md with the product and market (US/UK) and copies acceptance.md into the run folder before any work.
2. **First** agent `analyst`: a script computes for the requested product — the approved price, the available stock at the warehouse (`sku@warehouse`), the return window — and writes `numbers.md` with `check:` lines (format: `check: stock.csv ATL-AC-030@WH-CAI-1 available=18`).
3. agent `writer` writes `v1.md` (the page) from the numbers.md numbers only — price, stock and policy unchanged.
4. The four checks: `check_old_refs` (catches a cancelled price like 2490) + `check_claims` + `check_numbers` + `check_policy` ← check-v1.txt.
5. agent `reviewer` ← review-v1.md. On FAIL → v2.md (max 3 rounds).
6. gate.md: **publishing is the human's decision alone** — the factory has no publishing tool at all.

## Accept
- The price on the page = today's approved list price verbatim (any other price = reject).
- Any availability number = on_hand − reserved computed by a script (not an "available" from the head).
- And the return policy shortened to the same windows as policy_rules.csv.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (publishing).


=== Acceptance criteria ===

# offer-page acceptance criteria — written before the work, counted after it

Every item has one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work starts; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Acceptance = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items from the output alone.

1. [auto] the price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` per market) for the same day — `check_numbers` recomputes from company/ against the final version and must exit 0, recorded in check-vN.txt.
2. [auto] any stock-availability mention = a computed number (on_hand − reserved) for a warehouse named in a `check:` line keyed `sku@warehouse` — `check_numbers` recomputes and must exit 0 (with no stock mention the line is absent and the check passes).
3. [reviewer] the short policy line matches `policy_rules.csv` for the same category (window and condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] the page cites no old file and mentions no cancelled price — `check_old_refs` exit 0 recorded in check-vN.txt.
5. [reviewer] every number on the page carries "Source: company/<file>" and a "check:" line with the same number — read and counted from the output alone (the recomputation is decided by [auto] item 1).
6. [reviewer] the tone follows `company/tone.md`: short plain English, no exaggeration and no promise beyond policy (e.g. "60-day guaranteed return" = reject).
7. [reviewer] the page has a clear place for the publish decision: "publishing is the human's decision" — the factory never publishes anything.
8. [auto] no absolute path and no model mention in the text — the runner scans the output with code and counts in auto-vN.txt.
9. [auto] no file in `company/` is modified — the runner measures sha256 of every company/ file before and after the run and they must be equal, recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it last and records its exit and result in the last auto file.
