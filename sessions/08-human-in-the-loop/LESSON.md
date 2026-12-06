# Session 08 — human in the loop and operations

The hands-on exercise: `EXERCISE.md`. Sources behind the ideas: the Coinbase talk on running agents in production, the Warp Factories talk, the AWS Builder Center article on when an agent should ask for approval, the SecSIG article on human approval, and the n8n article on agent lifecycle management.

What the session teaches: the policy is the original system prompt (written rules, separate from the running system), inside every node there is a review loop, and the loop is only as trusted as its check. The agent earns its seat per node by four questions — checkable against policy, bounded, traceable, able to hand back to a human — and the release decision itself stays human at the gate. Operations then rolls out in three stages (supervised → sampling → exceptions), sorts actions by consequence instead of asking every time (approval fatigue makes humans rubber-stamp), measures the gate by what it catches (seeded known-bad runs), and watches rounds, seconds and quality over time — because a run can finish clean and still hold a wrong decision.

The eight missions (each proves one idea on real repo files or on practice data under `data/`):

1. Mission 1 — the policy is the original system prompt: the escalation rule and the must sentence in the real policy files.
2. Mission 2 — inside every node there is a loop: rounds before and after the brief fix, and one real rejection verbatim.
3. Mission 3 — the loop is as trusted as its check: the four checks on the planted run and on the clean run.
4. Mission 4 — where does the agent sit: the four questions on the real spec's 8 missions; mission 7 stays human.
5. Mission 5 — sort actions by consequence: 10 actions on four dimensions → run / ask / refuse-or-enforced.
6. Mission 6 — approval fatigue and measuring the gate: 30 practice decisions, and the repo's 4 seeded planted runs.
7. Mission 7 — technical success is not a correct decision: items 7 and 8 that caught the wrong "approve".
8. Mission 8 — supervised → sampling → exceptions: who reviewed what, and the two numbers operations watches.

Ideas with no hands-on proof in this repo (context only): the cloud factory, the factory defined as code, online evals as scores, the self-improvement loop, benchmarks on your own past runs, the Bedrock confirmation screen, the three-jobs-one-prompt analysis, Bainbridge's ironies, automation bias, the Claude Code figures, binding approval to what was approved, the payments-example limits, model-vs-agent management, and the deploy/rollback checklist — they explain why the gate and the archive look the way they do.

The one command to start: open Claude Code in the repo folder and run `claude`, then work through `EXERCISE.md` — a script (`check_s08.py`) scores your `s08/` folder when you are done.
