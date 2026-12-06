# PLAYBOOK — apply this factory at your place

You studied the course. You cloned the repo. Here is the whole path from clone to a factory that runs
on your own business — every step has a check, nothing is "done" on trust. Publisher: GP MAX.

## Step 1 — Clone and look before you run

```bash
git clone <your-fork-url> business-factory && cd business-factory
cat README.md gpmax.json
python3 tools/gpmax_setup.py inventory
```

ACCEPT: `inventory` prints your CLIs (found/missing) and env names (booleans) without a single error.

## Step 2 — Setup: grill, plan, apply

Say **"setup"** to your main agent (it loads `skills/setup/SKILL.md`), or drive the tool yourself:

```bash
python3 tools/gpmax_setup.py validate gpmax.json
python3 tools/gpmax_setup.py apply skills/setup/examples/answers.example.json   # then edit answers.json to yours
python3 tools/gpmax_setup.py doctor
cp .env.example .env   # type your values yourself — nothing else writes this file
```

ACCEPT: `SETUP_REPORT.md` ends the verdict **SETUP OK** and `doctor` prints "no problems found".

## Step 3 — First run, on the practice company

Run one line on the shipped fictional company (do not skip this to "save time" — it is your control
group, and it needs no keys):

```bash
./setup.sh
claude "/run-line weekly-report"     # from your main harness, in the repo root
cat runs/*/gate.md
```

ACCEPT: `python3 checks/check_run.py runs/<the-new-folder>` prints PASS, and `gate.md` exists.

## Step 4 — Read the evidence like the course taught

Open, in this order: `runs/<folder>/brief.md` → `acceptance.md` → `v1.md` → `check-v1.txt` →
`review-v1.md` → `test-v1.md` → `log.jsonl` → `flow.svg`. Find one thing the checks or the reviewer
rejected and one number that traces to a CSV. If you cannot find a rejection anywhere, run a planted
rejection reel once: `claude "/run-planted weekly-report"` — watch the factory catch a known error.

ACCEPT: you can say, in one sentence, who rejected what and on which evidence.

## Step 5 — Swap company/ for your data

Copy the repo first (`cp -Rp business-factory business-factory-mine`), then replace the practice data
with your own: products/prices, sales, customers, support, tone — keep the file names and the index
(`company/index.json`) shape, keep every file's owner and status fields honest. Regenerate the index the
way `tools/make_company.py` does, or by hand. Nothing fictional may remain once real data is in.

ACCEPT: `python3 checks/check_index.py` exits 0 on your data.

## Step 6 — Build your own line

Copy the template: `cp -Rp factory/skills/_template factory/skills/<your-line>`. Write `task.md` (the
fixed work), `SKILL.md` (steps), and `acceptance.md` — every numbered item with exactly one owner,
`[auto]` (a script enforces it) or `[reviewer]` (a human-equivalent judgment). Then `/new-line` and run it.

ACCEPT: `python3 tools/run_line.py <your-line>` completes and the run folder passes `check_run.py`.

## Step 7 — Run it dark, on a schedule, with a human gate

Put the line on a cron (`crontab -e` or your scheduler): the runner writes a run folder and stops at
`gate.md` — nothing leaves without your explicit yes. Review the week's runs every Monday: gates,
rejections, seconds per role, tokens. Cap your spend (the budget you set in setup) and check the cap is
still real once a month.

ACCEPT: two scheduled runs exist in `runs/`, both pass `check_run.py`, both still waiting at the gate
until you approved them — and at least one thing got rejected by a check, which means the factory is
actually watching.

---

The rule the whole playbook protects: **no number without a source, no delivery without a check, nothing
leaves without a human yes.** If any step's ACCEPT fails, fix that step — do not skip forward.
