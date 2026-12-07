# t06 — a small tuned model for one narrow job: the plan and the size math (idea 16)

## The narrow, high-volume task

Draft the first reply for a support ticket, by category. The repo's own bar for when
fine-tuning is worth it (factory/ROLES.md): one narrow task, measured quality below
target with **500+ checked examples**, and a cost a smaller tuned model would cut.

## Count the real examples we hold

```
import csv, collections
rows = list(csv.DictReader(open('company/support_tickets.csv')))
print('total', len(rows))
print(sorted(collections.Counter(r['category'] for r in rows).items()))
print('open', sum(1 for r in rows if r['status'] == 'open'))
```

Output:

```
total 120
[('acs', 5), ('cooking', 10), ('kitchen-small', 57), ('personal-care', 15), ('refrigerators', 9), ('tvs', 10), ('washers', 14)]
open 31
```

120 tickets, 7 categories, the biggest is kitchen-small with 57; 89 are resolved — only
resolved tickets give checked input/output pairs.

## The plan, following the standard workflow

1. Today: 120 real tickets, of which 89 resolved — far below the 500 bar. Honest verdict
   for the repo as-is: do not fine-tune yet; edit the agent file instead (the ROLES.md
   recommendation).
2. To reach the bar: a big hosted model writes synthetic examples per category, each one
   human-checked — 80 per category x 7 categories = 560 checked examples, over the bar.
   kitchen-small gets the most (its 57 real tickets show it is the volume case).
3. Train the small model on the pairs (a few GPU hours on a free-tier notebook class
   machine, per the course page), then quantize for the device.

## The size math (tools/edge_math.py)

```
$ python3 sessions/09-models-local-finetuning/tools/edge_math.py --params 270000000
model: 270000000 parameters
bits per weight  bytes per weight   file size
16 bits          2.0               540.0 MB   16 bits (bf16 - training precision)
8 bits           1.0               270.0 MB   8 bits (int8)
4 bits           0.5               135.0 MB   4 bits (q4)
2 bits           0.2               67.5 MB   2 bits
smallest vs largest: 16.0 bits -> 2 bits makes the file 8 times smaller
```

The same tuned 270M model ships at 540.0 MB in training precision, 135.0 MB at 4 bits —
and quantizing 16 bits to 2 bits makes the file 8 times smaller. At 135 MB it loads on a
phone: no network, no per-call cloud cost, and the customer tickets never leave the
device — privacy for free, which is the whole edge argument of idea 16.
