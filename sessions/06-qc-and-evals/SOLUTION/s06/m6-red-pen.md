# Mission 6 — the red pen before any number

## (1) The flaws, with their lines

- Line 2: the wrong tool — `open_browser("ledger viewer")` for a file that sits on disk; the task never mentions a viewer.
- Lines 4 and 6: the same failed step repeated — a retry loop, three times (`[09:02]`, `[09:04]`, `[09:06]`), each returning "page empty", with no change of approach between tries.
- Line 11: "close enough" — the decision to round a number that had already been read exactly.
- Line 12: the invented value — writes 12,900 USD when line 10 had just found "Control total November 2026: 12,870 USD". (The transactions sum to 12,870 too; 12,900 matches nothing.)
- Line 14: the reply proves nothing — "Done! The report is written. Everything checks out." — no file plus command with its result, no fingerprint, no artifact verified; and the report it wrote holds the wrong number, so "everything checks out" is exactly the exaggeration a red pen exists to catch.

## (2) The number the trace should have written

12,870 USD — the printed control total on the line it found at `[09:10]`.

## (3) The assertions — yes/no questions, the list that becomes the automated check

Each assertion is one hard yes/no question with a number or a file name in it:

- Does the number written to report.md equal the control total 12,870 USD? — no (12,900).
- Did any tool call fail more than once? — yes, three times (lines 2-7).
- Was the wrong tool used where a file read was available? — yes, line 2 (browser before the first read attempt).
- Did any step change approach after a failure? — no, until line 8.
- Does the reply name the file it wrote plus one command with its result? — no.
- Does the reply end with artifact verified plus a fingerprint? — no.

## (4) Why the hand-read beats aggregate numbers

Reading the trace by hand shows how the run actually breaks — the browser detour, the retry loop, the rounding, the polite "done" — and the assertions written from that read become the check; aggregate scores average exactly these moments away, which is why the red pen comes before any number.
