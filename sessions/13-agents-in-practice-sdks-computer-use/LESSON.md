# Session 13 — agents in practice: SDKs, frameworks, computer use and long-running runs

The full lesson text: your course page for session 13 (study notes + script). The hands-on exercise: `EXERCISE.md`.

What the session teaches: an agent is an LLM in a loop calling tools, and the harness around the model matters as much as the model — every codebase now carries a third layer, the AI layer. Long agents fail in three buckets — context, planning, verification — and the agent SDKs attack exactly those: durable checkpoints instead of one fragile container, approvals before sensitive actions, state on disk in files instead of in the window, and a separate judge that runs the result instead of trusting the builder's word. Browser agents read the page as structure, not as a screenshot — and every fetched page can carry instructions hidden from the human eye, so content is data, never commands. Routing — the cheap tier for mechanical work, the strong tier only where a judgment is bought — is what keeps a long-running agent's bill sane.

The six missions (each proves ideas from the session on real repo files or on practice data; one deliverable per mission in your `s13` folder):

1. Mission 1 — ideas 1 and 7: the harness around the model — this repo is one.
2. Mission 2 — idea 2: the three failure buckets, and where this repo blocks each.
3. Mission 3 — ideas 5 and 12: the run folder is the checkpoint, and the gate asks first.
4. Mission 4 — ideas 13 and 14: separate the builder from the judge — measured.
5. Mission 5 — ideas 10 and 11: the page the agent reads is not the page you see.
6. Mission 6 — ideas 9 and 16: route by tier, and the bill of a run.

Ideas 3 (the LangChain create_agent abstraction), 4 (the LangGraph runtime and middleware), 8 (two parallel agents from one SDK) and 15 (the personal AI OS) have no hands-on proof in this repo — the lesson covers them, and the session rule applies to them too: adopt the primitive that removes the bucket your runs actually fall into.

**To start:** make your `s13` folder next to the repo, run `python3 sessions/13-agents-in-practice-sdks-computer-use/tools/harness_scan.py` once — the session in one scan — then do the missions in `EXERCISE.md` and score yourself: `python3 sessions/13-agents-in-practice-sdks-computer-use/check_s13.py <your s13 folder>` — it must print PASS on all six.
