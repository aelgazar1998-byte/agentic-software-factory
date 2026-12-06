# Session 07 — security and permissions: a valid key is not a valid intent

The full lesson text: your course page for session 07 (study notes + script). The hands-on exercise: `EXERCISE.md`.

The ideas, each with its place in the repo:

1. **Valid credentials, no valid intent** — the April story: a routine fix on staging, an infrastructure token found in the workspace, production and its backup gone in about 10 seconds — nothing stood between the agent's judgment and the API. In the repo: `checks/check_policy.py --company` — the planted promise that a script catches, not a prompt.
2. **Four steps of governance** — one gateway (connect), a named identity on every call, a decision (allow / deny / quarantine / escalate / warn), and the log written before the action runs. In the repo: `runs/2026-12-03-weekly-report-1/log.jsonl` — one coordinator, a named who and a result on every line.
3. **Operator and authorizer** — the agent is its own principal; the operator moved the action (attribution only, it never widens access); the authorizer is the human who approved the credential, for the credential's whole life. In the repo: `factory/commands/gate.md` + `factory/ROLES.md` — the orchestrator must never approve its own gate.
4. **The ceiling is the minimum of three layers** — the credential fixed at issuance (never widened), the agent policy (no human scope), the owner's live policy (re-evaluated on every call). In the repo: `company/policies.md` + `company/policy_rules.csv` — a promise never creates policy.
5. **When the filter is empty** — the cleanup story: a keep-list stage evaluated to empty, the selector matched everything; in the talk's telling about 200 workloads, 20 engineers, 90 seconds. In the repo: `sessions/07-security-and-permissions/data/` (practice data — invented for training).
6. **Budget, not token** — a scope list is boolean (yes or no per verb); a budget has four dimensions: how much, how fast, what it can undo alone, who watches. In the repo: the `tools:` lines of `factory/agents/*.md` — and what they cannot express.
7. **Asymmetric verbs** — same-size actions, different blast radius by direction: give the agent the verbs that fail loud on a dashboard, keep humans on the verbs that fail silent. In the repo: the planted run `runs/2026-12-03-offer-page-planted-1` + `checks/check_run.py`.
10. **The prompt is not a barrier — enforce outside the agent** — unwritten counts as allowed, attention fades and compacts, subagents inherit partial context; so the policy runs as deterministic code in a trust domain the agent cannot edit. In the repo: `mcp/company_door.py` — refusals that live in code, not in any prompt.

(Also in the lesson text, with no mission here: assume misalignment; the package-install payload and the file-write tool that wrote itself new tools; the sandbox shrinks the blast radius but never protects what you placed within reach; before any widening — test the controls, log the decisions, measure the honest work, read the model card.)

The missions: 8 hands-on proofs, the mission number = the idea number — 1, 2, 3, 4, 5, 6, 7, 10 in `EXERCISE.md`. Every number is scored by a script.

One command to start: `python3 business-factory/sessions/07-security-and-permissions/check_s07.py s07` — score at any moment; the missions and their inputs are in `EXERCISE.md`.
