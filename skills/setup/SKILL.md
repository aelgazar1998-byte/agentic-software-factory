---
name: setup
description: Set up any GP MAX factory repo on the user's own tools — inventory their CLIs and env names, grill them one question at a time, write a plan and tickets, apply the choices with tools/gpmax_setup.py, and verify with the smoke test. Use when the user says "setup", "install/configure this repo/factory", or clones the repo for the first time. Works for any main harness (this skill is harness-agnostic) and never reads or writes a secret value.
---

# setup — configure this factory on YOUR tools

You (the main agent, whatever harness runs you) walk the user from a fresh clone to a verified working
factory on **their** engines, **their** budget, **their** human gates. Three hard rules:

1. **One question at a time**, recommended answer first. The user can answer "y" and keep reading.
2. **Names, never values.** You may ask "is your token set?"; you never ask the user to paste a key into
   the chat, and no file you write ever holds a secret value. The user types keys into `.env` themselves.
3. **Evidence over claims.** "Done" means the smoke test exited 0 and SETUP_REPORT.md says SETUP OK.

## 1. Read

Read `gpmax.json` — the manifest: harnesses (CLIs this repo can drive), roles (the cast and who must
differ from whom), secrets (env NAMES only), install steps, the smoke test, the playbook.
If `gpmax.json` is missing, infer the same shape from `README.md` + `factory/ROLES.md`, draft a manifest,
save it as `gpmax.json`, and tell the user you drafted it. Also read `factory/models.conf` (the one place
a role's engine is set) and `factory/delegation/` (how to hand a role to another engine).

## 2. Inventory

Run `python3 tools/gpmax_setup.py inventory` and show the user the result: which CLIs exist on their
machine, which env NAMES are set (a boolean each — the tool never reads values), and which repo files are
wired. This is what the Grill builds on — you ask about the tools they actually have, not a wishlist.

## 3. Grill

One question at a time, recommended answer first. Order:

1. **Which is your MAIN harness?** (the interactive session you talk to — orchestrator role). Recommend
   the one you are running in right now, if it is in `gpmax.json` → `harnesses`.
2. **Which other tools do you have?** Only ones inventory found; each becomes a lane or stays unused.
3. **One command per role.** Walk the manifest roles the user actually needs. Default to the manifest's
   `default:` lines. Enforce the independence rule out loud: **reviewer must differ from writer** — the
   manifest marks `must_differ_from`; refuse a setup that violates it (the tool validates it too).
4. **Budget cap.** A number per month, or "subscription only". This becomes a human gate.
5. **Human gates.** What may never happen without an explicit yes (publishing, sending, spending over the
   cap). Recommended defaults are in `answers.example.json`.
6. **Their own data/projects.** The repo ships a fictional practice company — ask what real data they will
   swap into `company/` after the first verified run. Recommend: first run on the practice company, then
   swap.

Write the answers to `answers.json` (copy the shape of
`skills/setup/examples/answers.example.json`). Booleans only for env names.

## 4. Plan

Write `SETUP_PLAN.md`: the chosen main harness, the per-role table (role → engine → why), the env names
that must be set for those choices, the budget, the gates, and what stays manual. One page. If a choice
needs something the user does not have (a CLI that is missing, an endpoint with no token), the plan says
so and offers the nearest wired alternative instead of stopping.

## 5. Tickets

Turn the plan into a checklist. Each ticket: one action + one acceptance command. Minimum set:

- [ ] `factory/models.conf` carries the chosen role commands — ACCEPT: `python3 tools/gpmax_setup.py validate gpmax.json`
- [ ] `.env.example` matches the env contract — ACCEPT: `grep -c . .env.example` (≥ 1 line per secret)
- [ ] setup ran clean — ACCEPT: `zsh setup.sh`
- [ ] smoke test green — ACCEPT: the manifest `smoke_test.cmd`, exit 0
- [ ] `SETUP_REPORT.md` written and says SETUP OK — ACCEPT: `grep -q "SETUP OK" SETUP_REPORT.md`

## 6. Execute

Run `python3 tools/gpmax_setup.py apply answers.json`. The tool: validates the answers against the
manifest (ids exist; independence pairs differ), writes `factory/models.conf` from the role choices,
writes `.env.example` from the manifest secrets (names only), runs `setup.sh`, runs the smoke test, and
writes `SETUP_REPORT.md`. It never reads or writes a secret value.
Then hand the keyboard to the user for exactly one step: **`cp .env.example .env` and type the values in
themselves** (only if any of their choices need a token — the default logged-in-CLI path needs none).

## 7. Verify

1. Run the manifest smoke test yourself; it must exit 0.
2. `python3 tools/gpmax_setup.py doctor` — no problems.
3. `grep -q "SETUP OK" SETUP_REPORT.md`.
4. Open `SETUP_REPORT.md` with the user: choices, env-name booleans, the smoke result.
5. First real proof: run one line on the practice company (`claude "/run-line weekly-report"` from the
   repo root, or the equivalent first task on their main harness), then `cat runs/*/gate.md` together.
   The factory is "setup" when the gate file exists — not before.

## Install this skill elsewhere

- **Claude Code:** `cp -R skills/setup ~/.claude/skills/setup` (project skills also work: they are read
  from `.claude/skills/` after `./setup.sh`).
- **Codex / Antigravity / other agent CLIs:** they have no skill folder — point them at `AGENTS.md` at
  the repo root; it tells any agent to load `skills/setup/SKILL.md` when the user says "setup".
- **Any other harness:** paste this file into the agent's project context; the tool it drives is
  `tools/gpmax_setup.py`, which is harness-agnostic.
