# Lab 5: memory

Goal: the worker loads the newest 20 lessons before work and adds one after, so nothing is told twice.

Commands:

    bash demo.sh                                  # seed 23 sample lessons, then load
    python3 add.py "lesson" --source "where"      # save one lesson
    python3 add.py "lesson"                       # no source -> refuses, rc 2
    python3 load.py                               # show newest 20, archive the rest

What you should see (from a real run):

    $ bash demo.sh
    seeded 23 lessons (source: demo 19:08:17)
    2026-12-19 | demo 19:08:17 | price beats copy, measure before you write
    ... (18 more lesson lines) ...
    2026-12-19 | demo 19:08:17 | end every run with the measured number
    loaded 20, archived 4

    $ python3 add.py "lesson"
    no source: add --source "where it came from" (rc 2)

Nothing is deleted: load.py copies older lessons to archive.md. archived is the count of older lessons, on every run, so a second run prints loaded 20, archived 4 again.
Paste the line in agent_line.txt into CLAUDE.md or AGENTS.md. Change and try: set KEEP = 5 in load.py and run python3 load.py again.
