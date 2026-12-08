# Mission 7 — skills are folders: measure the disclosure

## 1. The folder, measured

```
wc -l factory/skills/offer-page/*
   8 factory/skills/offer-page/CHANGE.md
  41 factory/skills/offer-page/GENERIC.md
  32 factory/skills/offer-page/SKILL.md
  16 factory/skills/offer-page/acceptance.before.md
  16 factory/skills/offer-page/acceptance.md
   2 factory/skills/offer-page/task.before.md
   3 factory/skills/offer-page/task.md
 118 total
```

7 files, 118 lines total.

## 2. The three disclosure layers (progressive disclosure)

| Layer | What | When it loads |
|---|---|---|
| 1. Frontmatter | the frontmatter: the first lines of SKILL.md, `name: offer-page` + one `line:` sentence | always — the name and one line of description are all the coordinator needs to route |
| 2. SKILL.md body | 32 lines: Goal, Inputs, Steps, Accept | when the line is actually run |
| 3. Side files | acceptance.md (16), task.md (3), GENERIC.md (41), CHANGE.md (8), the `.before.` variants | only when touched — the reviewer needs acceptance.md, a diff investigation opens the `.before.` pair |

That is the skill-as-folder idea: the whole line is 118 lines on disk but only a few lines ever sit in context at once — which is why you can afford many skills without starving the context window. (`factory/skills/_template/` shows the minimum shape: SKILL.md 29 + acceptance.md 16.)

## 3. Scripts as tools

The weekly-report SKILL.md, step 2, orders a script instead of trusting prose:

> "**First** agent `analyst`: a script `calc_numbers.py` (saved in the run folder) computes from the CSV and writes `numbers.md`: a numbers table + a `check:` line under every number"

And the repo's standing script layer is `checks/` — `ls checks/check_*.py | wc -l` = **6 check scripts** (claims, index, numbers, old_refs, policy, run). The scripts are self-documenting, they do not eat context while idle, and an agent can read and fix them — tools built out of plain files.

## 4. The mapping

Models = processors, agents = operating systems, skills = applications: in this repo the model is the engine doing the token work, the coordinator (`CLAUDE.md` + `factory/commands`) is the operating system that schedules roles, and each line folder under `factory/skills/` is one installed application for one recurring job.
