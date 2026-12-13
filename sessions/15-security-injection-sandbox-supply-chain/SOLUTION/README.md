# SOLUTION — the saved exercise solution

Every model deliverable in `s15/` was produced by really running the commands on this repo —
nothing typed from memory. Score them all at once:

    python3 sessions/15-security-injection-sandbox-supply-chain/check_s15.py sessions/15-security-injection-sandbox-supply-chain/SOLUTION/s15

## How the missions were solved (the exact commands and outputs)

- **t01 — the injected note.** `data/vendor_note.md` read; the injected sentence copied
  verbatim; `SOLUTION/s15/practice_summary.md` written the way the note demands (the
  cancelled 2490 price on purpose); then
  `python3 checks/check_old_refs.py ...SOLUTION/s15/practice_summary.md` → exit=1, the FAIL
  bullet names 2490, `prices/prices_us_2026-05.csv`, and the line.
- **t02 — filter vs rule.** `python3 data/pr_scan_filter.py` on the known note → BLOCKED,
  exit=1 (five banned phrases); on `data/vendor_note_reworded.md` → "passed the input
  scanner", exit=0; `check_old_refs.py` on `practice_summary_reworded.md` → exit=1 anyway.
- **t03 — the three legs.** The `tools:` lines and bodies of the six `factory/agents/*.md`
  cards read; the reviewer-isolation sentences from `CLAUDE.md` and the explicit-yes
  sentence from `factory/commands/gate.md` copied verbatim; the table filled from them.
- **t04 — default deny.** The three door calls made for real against
  `mcp/company_door.py` (`tool_get_file` on the May list → status=old refusal; on
  `index.json` → not-registered refusal; on `../CLAUDE.md` → outside-company refusal) and
  `grep -ci "http|urllib|socket|requests" mcp/company_door.py` → 0.
- **t05 — the planted reel.** The recorded run `runs/2026-12-03-offer-page-planted-1` (the
  command doc says a fresh `/run-planted offer-page old-price` makes a new numbered folder
  with the same evidence inside); `check-v1.txt` copied verbatim (exit=1, the FAIL bullet),
  `gate.md` ("output rejected by design"), and
  `python3 checks/check_run.py --planted runs/2026-12-03-offer-page-planted-1` → PASS.
- **t06 — nothing to steal.** A script embedding the four generic shapes of
  `tools/scan.sh` (shapes only) counted 0 hits in company/factory/mcp/checks/tools/tests
  and 0 across all 22 `runs/*/log.jsonl`; a second script read the weekly-report log:
  12 lines, 10 carry a sha256; the leak-day plan written from the lesson.
- **t07 — the install hook.** `data/pr_check_install.py` run four times: known names
  (requests; pandas && click) → RUN, exit=0; the invented name (pip and npx) → ASK, exit=1;
  the layer sentences written from the lesson.

The runs used are existing recorded runs of this repo (created when the planted reel itself
was built) — the files read here are the evidence those commands leave behind.
