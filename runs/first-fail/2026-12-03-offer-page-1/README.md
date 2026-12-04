# First real failure — offer-page-1 (moved from runs/ to the first-fail archive)

- What happened: the analyst role wrote lines itself into the run's log.jsonl ("calc_numbers.py → numbers.md" with seconds 0.0) — the log lived inside the run folder, so any process could write to it.
- How it was caught: `checks/check_run.py` — the run-evidence rule: a role line with seconds less than 2 is a hand-written line, not real work, so the check rejected the folder.
- The fix: the log now belongs to the runner alone — during the run it is written to a temp file outside the folder and moved in at the end of the run or on any exit; and any coordinator file (log/gate/check-*/auto-*/review-*/acceptance/brief) that a role wrote is moved to worker-extra/ and recorded in a single log line without counting as a failure.
- The reviewer rejected v1 (from review-v1.md, item 5): "the "5.5 L" number in the title (the product capacity from products.csv) carries a Source but there is no "check:" line containing 5.5 — the rest is covered" — the file's last line: FAIL.
- v2 passed: the four checks exited 0, and the reviewer said PASS in review-v2.md (recorded in the log as result=passed).
