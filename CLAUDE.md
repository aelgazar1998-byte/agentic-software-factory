# The Atlas Home factory — working rules

- Atlas Home is a **fictional** company — all of its data is for training. Nothing real here.
- The main chat = **the coordinator**: it distributes work to agents (writer / analyst / reviewer / tester) and receives the results.
- **Model names live only in `factory/models.conf`** (one line per role: `role=<cli command>`) **and in the agent frontmatter** (`factory/agents/*.md` — plus `factory/ROLES.md` and `factory/delegation/`, which quote those lines). Do not name a model anywhere else; change the engine by changing one line there, or with `RUN_CLI_<ROLE>` for one run. The cast table: `factory/ROLES.md`.
- **The coordinator never writes the final output itself.** The output comes from the `writer` agent, the numbers from the `analyst` agent via a script, and the review from the `reviewer` agent alone.
- **No delivery without:** the `checks/` passing + an independent review PASS + a tester PASS (the tester re-runs the result and checks every number and cited file) + the human gate (`gate.md`).
- **Nothing leaves the company** (publishing / sending / download) without an explicit "yes" from the human.
- Facts come from the company door `company_door` (the MCP): `list_files` / `get_file` / `search`.
- Any file with status `old` in `company/index.json` is **rejected** — the door refuses it with the reason; do not go around it.
- Every number carries a `Source:` line and a `check:` line — and `check_numbers` recomputes it afterwards.
- Every delivery is recorded in `runs/<folder>/log.jsonl`: who, to, what, why, the result, the seconds.
- All runs live in `runs/<date>-<line>-<N>/` and the last word in each must be `python3 checks/check_run.py <folder>` = PASS.

## Separation of roles — what is enforced mechanically and what is instruction-only (honestly)

- **Enforced mechanically:**
  - Agents run in **separate contexts**: a subagent gets its own context (or its own headless session). The reviewer runs in an **isolated temp folder**: the process cwd is a fresh folder holding just two plain copies — the output + `acceptance.md` — and the prompt uses file names only, with no paths at all. The verdict is read from the temp folder, moved into the run folder, and the folder is deleted. Same isolation for the independent reviewer in one-chat.
  - **The known limit of this isolation:** it isolates cwd and context — the process can still open absolute paths if its tool rules allow. What actually separates things is that the prompt carries no paths at all and the folder holds only two files.
  - `checks/` scripts = code that exits 0/1 — no judgment calls in them.
  - The `company_door` door refuses an `old` file in code.
  - `check_run.py` rejects any run missing its files — including a run whose one-chat lines share a pid without a mode line, or a role missing `attempts`.
- **Written instructions only (instruction-only):**
  - "The coordinator does not write the output itself" — if everything ran in one session no technical barrier would stop it; this is a written rule enforced through review.
  - The human gate: no code blocks publishing — the block works because publishing steps do not exist in the factory at all, and any exit requires an explicit "yes".
  - "Self-review" in one-chat runs: the same session writes and reviews — separation there is instruction, not enforced, and this debt is declared explicitly on the first line of the review.
- **The practical rule:** every real run runs in separate sessions, and the reviewer always gets a clean context holding acceptance.md + the output only.
