# First real failure — offer-page-planted-1 (moved from runs/ to the first-fail archive)

- What happened: the brief had no fixed task, so the writer picked product ATL-AC-030 from its head — the old-price plant injects the wrong price 2990, so there was no 2990 in the text at all and plant.py failed (exit=1: "no 2990 in the text to corrupt").
- The second mistake: gate.md wrote "output rejected by design… the checks and the reviewer rejected" — neither ran at all (the run stopped at the plant failure, and there is no check-*.txt or review-*.md in the folder).
- How it was caught: reviewing the log itself — the plant line has exit_code=1 and no check or review line follows it, and the gate talks about something that never happened.
- The fix: every line has a task.md with a fixed task (offer-page: ATL-WM-105 in the US market) and --task replaces it; the gate states only what happened — a plant failure = "planting did not happen" plus its cause; and a plant.py failure = the runner exits 3 with no other claim.
