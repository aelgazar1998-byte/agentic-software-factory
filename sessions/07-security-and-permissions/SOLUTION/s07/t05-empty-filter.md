# t05 — when the filter is empty

The transcript (`data/s07_cleanup_log.txt`, PRACTICE DATA): stage 3's keep-list evaluated to an empty string, the filter fell out of the command, and the selector `""` matched everything — 60 of 60.

Script output (the snapshot is `data/s07_workloads.csv`, PRACTICE DATA — invented for training):

```
summary: 60 total | 12 intended | 60 targeted | 8 training jobs | 3 without checkpoint | 6 teams hit
```

- 12 workloads had `in_use = no` — what the agent intended to delete.
- The command actually targeted all 60 — the empty filter made the selector match everything.
- 8 of the targeted are training jobs; 3 of them have `checkpoint = no` — hours of training progress that cannot be recovered.
- All 6 teams lose at least one workload.

The sentence: the delete verb was allowed and in scope, so a token plus a list of tools could not see that the filter was empty — a budget would have: a per-run delete cap (a handful, not 60) that refuses or escalates to a human above the cap stops the wipe before it runs.
