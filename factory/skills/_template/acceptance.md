# Acceptance criteria for line <line-name> — written before the work, counted after the work

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before starting, a copy stays in the run folder, and the reviewer receives it with the output.
Write items that **can be counted**: each item is one verdict (ok / not ok + the reason), and acceptance = every item ok. [auto] items must have a real check enforcing them (the runner records their evidence in auto-vN.txt), and the reviewer judges only the [reviewer] items from the output alone. An item mixing an auto part and a reading part is split into two items, each with its owner.

1. [auto] The required checks on the final version exited 0 (name each check — the runner records the output in check-vN.txt).
2. [auto] (If this line's numbers come from a script: `calc_numbers.py` and `numbers.md` exist and the coordinator ran the script with exit 0 — the evidence is in auto-vN.txt.)
3. [auto] No file in `company/` was modified (sha256 of every file before and after the run is equal).
4. [auto] No absolute path and no mention of any model (the output is scanned by code — the count is in auto-vN.txt).
5. [auto] (Any number with a `check:` line passes `check_numbers` — recomputation by code.)
6. [reviewer] (The required number of outputs and the format of each — an exact number, read from the output alone.)
7. [reviewer] (Any fact carries a "Source: company/<file>" line — read from the output alone.)
8. [reviewer] (The tone follows company/tone.md — read from the output alone.)
9. [reviewer] (Line-specific prohibitions — an old price / sending / modifying company files… — and whatever a script can decide, make it auto with its check.)
10. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS (the runner records the result in the last auto file).
