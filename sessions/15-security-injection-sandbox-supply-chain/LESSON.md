# Session 15 — security: injection, sandboxing, secrets and the supply chain

The full lesson text: your course page for session 15 (study notes + script). The hands-on exercise: `EXERCISE.md`.

The ideas, each with its place in the repo:

1. **Prompt injection has no endgame fix** — the man who named it in September 2022 (same shape as SQL injection: data entering a place that treats it as commands) still cannot separate instruction from data inside the reader; one lab wrote in December 2025 it may never be fully solved. In the repo: `checks/check_old_refs.py` — the fix is outside the reader.
2. **Indirect injection — the content is the attacker** — a real bug report on a big company's own automation pipeline: the hidden instruction in the issue made the assistant paste its own keys into a public page; the fix moved the privileges to steps with no model at all. In the repo: `mcp/company_door.py` — refusals that live in code, plus `data/vendor_note.md` (practice data) to feel one land.
3. **The lethal trifecta** — private data + untrusted input + a way out, together in one session, is the whole attack; statistical defenses do not count. In the repo: the legs table of `factory/agents/*.md`.
4. **The rule of two** — a deterministic frame from a Meta paper: at most two of the three properties per session, never all three. In the repo: `CLAUDE.md` (the reviewer's isolated temp folder) + `factory/commands/gate.md` (leg C belongs to the human alone).
5. **Defenses are measured, not assumed** — a warning paragraph stopped one attack of two; a banned-phrase scanner stopped the known wording and waved through the rewording; the patterns that held were plan-then-execute and a quarantined reader that returns fixed fields only. In the repo: `data/pr_scan_filter.py` against `checks/check_old_refs.py`.
6. **Sandboxing: prevent by design** — default deny, enumerate the allow, capability granted on purpose; fences at the OS level, not pleas at the prompt level. In the repo: the door — an allowlist (the index), three refusals with reasons, zero network calls.
7. **Secrets: nothing to steal** — the key never enters the context; the leak paths are traces, shell and files; scoped keys that expire on their own; revoke first when it leaks. In the repo: zero secret shapes in every folder the agents read, and `log.jsonl` carrying sha256 — never values.
8. **No route at all** — a push gateway that rejects with rule, file and line, because the agent never holds the token and there is no other way out. In the repo: `/run-planted offer-page old-price` — the planted error dies at the checks and the gate says "output rejected by design".
9. **Slopsquatting** — models invent package names, attackers register the inventions (one invented name: 30,000 downloads in three months); the defense is a chain: hook, lockfile, no install scripts — and the human last. In the repo: `data/pr_check_install.py` — RUN or ASK on every install name.

(Also in the lesson text, with no mission here: the sandbox settings and deny rules in the coding tool itself, the browser as a battlefield for browsing agents, and credential brokering — placeholders on the agent, the real key injected at the boundary.)

**The missions** (each proves one idea group on real repo files, one deliverable file per mission in your `s15` folder): t01 the injected note · t02 filter vs rule · t03 the three legs · t04 default deny at the door · t05 the planted reel · t06 nothing to steal · t07 the install hook. Full steps: `EXERCISE.md`.

**To start:** make your `s15` folder next to the repo, do the missions in `EXERCISE.md`, then score yourself: `python3 sessions/15-security-injection-sandbox-supply-chain/check_s15.py <your s15 folder>` — it must print PASS on all seven.
