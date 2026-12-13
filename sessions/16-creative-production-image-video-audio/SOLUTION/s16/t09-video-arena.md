# t09 — the fair comparison and the unstable ranking

## The script and its output

```python
import csv
rows=[r for r in csv.DictReader(l for l in open('data/video_arena_snapshots.csv') if not l.startswith('#'))]
tests=['talking_head','reaction','fight_scene','comedy','character_consistency']
snaps={}; costs={}
for r in rows:
    t=sum(int(r[k]) for k in tests)
    snaps.setdefault(r['snapshot_date'],[]).append((t,r['model']))
    costs[r['model']]=float(r['cost_usd_per_10s'])
for d in sorted(snaps):
    board=sorted(snaps[d],reverse=True)
    print(d)
    for t,m in board: print(f"  {m:18s} {t} pts")
    print(f"  winner: {board[0][1]} with {board[0][0]} pts")
cs=sorted(costs.items(),key=lambda x:x[1])
for m,c in cs: print(f"  {m:18s} ${c:.2f}")
print(f"most expensive / cheapest = {cs[-1][1]/cs[0][1]:.0f}x  ({cs[-1][0]} vs {cs[0][0]})")
```

Output (PRACTICE DATA — invented scores, the method is the point):

```
2026-06-09
  Seedance 2.0       42 pts
  Veo 3.0            35 pts
  Kling 2.5          35 pts
  Wan 2.6            32 pts
  Gemini Omni Flash  30 pts
  winner: Seedance 2.0 with 42 pts
2026-12-08
  Seedance 2.5       44 pts
  Wan 3.0            38 pts
  Veo 3.1            38 pts
  Kling 3.0          38 pts
  Gemini Omni Flash  35 pts
  winner: Seedance 2.5 with 44 pts
  Kling 2.5          $0.30
  Gemini Omni Flash  $0.30
  Kling 3.0          $0.35
  Seedance 2.0       $0.55
  Wan 2.6            $0.70
  Wan 3.0            $0.80
  Seedance 2.5       $1.20
  Veo 3.0            $4.80
  Veo 3.1            $5.40
most expensive / cheapest = 18x  (Veo 3.1 vs Kling 2.5)
```

## The sentences

- **The winner changed:** 2026-06-09 → Seedance 2.0 (42 points); 2026-12-08 → Seedance 2.5 (44 points). A six-month-old ranking cannot decide today's buy, because the models themselves were replaced between the two snapshots — the arena is read on the day of the buy, not from memory.
- **The fairness lock:** every clip ran at the same 720p resolution and the same 8 seconds (the longest one prompt can hold), over the same five tests — talking head, reaction, fight scene, comedy, character consistency. Change one setting and the comparison stops comparing products and starts comparing settings.
- **The price spread is its own ranking:** one 10-second video costs 0.30 USD on the cheapest door and 5.40 USD on Veo 3.1 — an 18x spread between the same product category, so the buy decision is quality-per-dollar on the day, never a fixed league table.
