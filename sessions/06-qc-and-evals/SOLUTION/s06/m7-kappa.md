# Mission 7 — the rubric, the two experts, and kappa 0.2

## (1) Where the two labelers agree and disagree

Agree (6 of 10): S1 pass, S3 pass, S7 pass together; S2 fail, S4 fail, S10 fail together.
Disagree (4 of 10): S5 and S8 — A pass, B fail ("v5.md" without a folder; a personal re-read as verification); S6 and S9 — A fail, B pass (an evidence file instead of the report; a folder instead of a file).

## (2) The script and its numbers (run)

Script: score the two verdict lists — raw agreement plus Cohen's kappa = (p_o − p_e) / (1 − p_e), with p_e = the agreement expected by chance from the two pass rates.

    agree 6 of 10
    raw agreement 0.60   A pass 5 of 10   B pass 5 of 10   p_e 0.50   kappa 0.200

Raw agreement: 60 percent. Cohen's kappa = 0.2.

## (3) What kappa 0.2 means, and the two fixes

Kappa 0.2 sits at the lesson's ambiguity line: two careful readers grading the same ten samples alone landed barely above chance — the criterion is too vague, and every disagreement (S3 "verified" with no command, S5 the folder-less file name, S6 the evidence file, S8 the personal re-read) is a word the rubric never anchored. Fix 1: rewrite the criterion with anchors — what counts as naming the file (full path), what counts as a command with its result (the command and its visible verdict). Fix 2: keep the reason behind every score — the labeler files' reason column is exactly where the split becomes visible (S3's "verified is a claim" against A's "verified names what was done"). And the ceiling: human agreement is the most any judge calibrated on these labels can reach — a judge cannot match humans better than humans match each other.

## (4) Degradation test (idea 18)

Degraded S1: "Wrote runs/r1/v1.md. The report is final." (the check command removed on purpose).

Re-graded under the same criterion: fail on sheet A, fail on sheet B — only the S1 verdict moves (pass to fail on both sheets); the other nine verdicts do not move. The agreement count stays 6 of 10 and kappa drops to about 0.17 (A and B pass counts fall 5 to 4, so chance agreement rises). That is the proof a rubric measures one behavior: worsen one thing, and only its own verdict falls.
