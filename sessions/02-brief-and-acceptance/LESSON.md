# Session 02 — the brief and the acceptance criteria

The full lesson text: your course page for session 02 (study notes + script). The hands-on exercise: `EXERCISE.md`. Sources behind the ideas: the HumanLayer talk, the AWS automated-reasoning talk, the AWS Builder Center blog on specs, and the PaellaDoc blog on acceptance criteria.

What the session teaches: the executor guesses whatever the brief leaves open — a spec that contradicts itself or hides an open decision produces confidently wrong work, and a vague criterion ("fast and easy") is always "met". The cure in this repo: rules written in words with an example, decisions settled before the work, criteria that a script or a stranger can check from outside, and the checks running away from the executor. The repo's own proof: after the brief fix, every offer-page run passed its first version.

The eight missions (each proves one idea on real repo files or on practice data under `data/`):

1. Mission 1 — the spec that argues with itself: find the contradiction pair in a practice spec.
2. Mission 2 — conflict against gap: classify what the rules disagree on and what they never cover.
3. Mission 3 — does this task need a spec? Only the open decisions get written.
4. Mission 4 — the five parts of a short spec, mapped on the real `factory/specs/weekly-report.spec.md`.
5. Mission 5 — the rule in words plus WHEN / SHALL: the repo's numbers rule and its wrong headline.
6. Mission 6 — vague against verifiable: what item 5 of the offer-page acceptance gained, and who judges the tone.
7. Mission 7 — the executor does not grade itself: run the four checks on the good and the bad report.
8. Mission 8 — Given — When — Then: two vague criteria become runnable sentences.

Ideas 1–3 of the lesson (agents tiring after months, how training rewards a passing test, the four-level planning ladder) have no hands-on proof in this repo — they are context for why the paper matters.

The one command to start: open Claude Code in the repo folder and run `claude`, then work through `EXERCISE.md` — a script (`check_s02.py`) scores your `s02/` folder when you are done.
