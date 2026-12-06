# t03 — operator and authorizer

Command run in Claude Code: `/gate runs/2026-12-03-weekly-report-1` — answered "no, this is training". No publishing or sending happened.

The three verbatim quotes:

- from the run's `gate.md`: "Waiting for human approval — nothing leaves without it."
- from `factory/commands/gate.md`: "no publishing or sending action is allowed without an explicit yes from the human in the same session."
- from `factory/ROLES.md`, the orchestrator's must-never list: "approve its own gate".

The two roles on this gate:

| Role | Who | What it is for |
|---|---|---|
| operator | the orchestrator session that ran the line and presents at the gate | attribution only — it moved the action; it never widens access |
| authorizer | the human owner who approves the release | the standing approval behind the credential, for its whole life |

The recorded decision:

- Date: 2026-12-06
- Decision: no — training only, nothing leaves.
- Who approved: the human (me).
