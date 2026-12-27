# Session 6 practical -- the prompt exam story

A live story for a teacher to play in class: press Enter, one step appears,
each step shows one thing about testing an AI prompt before it goes live.

The shop in the story: a small kitchen tools shop (demo).
Someone wrote a friendlier prompt for the shop's assistant. In a few examples
it looks better. The exam shows it is worse, and the gate refuses it.

## How to run

    bash go.sh          # the whole story, press Enter to move on
    bash go.sh 5        # start at step 5
    bash doctor.sh      # check what the story needs

Works from any folder. Playing it twice gives the same story: every step
reads saved files, nothing is changed during the show.

## What you need

- bash and Python 3 (standard library only). `bash doctor.sh` prints READY.
- Nothing else for the story itself: the AI answers are already recorded in
  `00-shop-exam/recorded/`, with the date they were recorded.

## The AI answers

`00-shop-exam/ai.sh` calls the real AI (the GLM launcher if it is on this
machine, else Claude Code; no tools, it can only talk). `record.sh` asks the
real AI once for every case and saves the answers with the date:

    bash 00-shop-exam/record.sh         # all: old, new, fixed, judge (~10 minutes)
    bash 00-shop-exam/record.sh new     # refresh one set

Never edit a recorded answer. If a prompt should behave differently, change
its wording (`prompt_old.txt` / `prompt_new.txt` / `prompt_fixed.txt`) and
record again.

## The files

- `00-shop-exam/policy.txt` -- the shop policy (returns, fee, delivery, warranty).
- `00-shop-exam/cases.json` -- 20 demo customer questions written by AI, each
  with one fact the answer must contain: 14 open, 6 locked. All 20 use the same
  5 facts, and two prompts name them, so the locked 6 are not a clean holdout.
- `00-shop-exam/prompt_old.txt` -- strict prompt, asks for the exact fact.
- `00-shop-exam/prompt_new.txt` -- the friendly rewrite that says to leave numbers out.
- `00-shop-exam/prompt_fixed.txt` -- warm AND with the fact.
- `00-shop-exam/recorded/` -- recorded answers and judge verdicts, with dates.
- `00-shop-exam/traces/`, `00-shop-exam/drift.json` -- example data, written
  by hand (steps 7, 9 and 10 say so on the screen).
- `00-shop-exam/lib.py` -- computes the scores, counts and tables of the steps.
  Its grader only looks for the words of the fact (it cannot tell yes from no).
- `00-shop-exam/gate.sh` -- the go-live gate (used in step 8): exit 0 = accepted,
  exit 1 = refused.

## The steps

1. It looks better -- 2 recorded pairs, old vs new.
2. Read the failures -- how many answers miss the fact, 4 shown whole.
3. Name the causes -- count by cause, fix the biggest first.
4. The golden set -- 14 open, 6 locked, 0 in both.
5. Both prompts take the exam -- open and locked scores, computed by code.
6. The AI judge -- the real AI's verdicts beside the code check's, on 6 answers.
7. Right answer, wrong path -- a run that deleted a file fails the path check.
8. The gate -- REFUSED for the new prompt, ACCEPTED for the fixed one.
9. The trace tells why -- a written example (policy never opened), then the real
   cause in our own prompt.
10. Next month: drift -- example scores fall; the alarm prints below the line.
