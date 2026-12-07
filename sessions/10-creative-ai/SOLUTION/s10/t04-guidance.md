# t04 — the guidance scale trades diversity for quality (idea 2)

Script run on `data/guidance_runs.csv` (PRACTICE DATA):

```
guidance 2: quality 5.02 diversity 0.820 saturated 0/5
guidance 4: quality 6.88 diversity 0.616 saturated 0/5
guidance 8: quality 8.94 diversity 0.302 saturated 0/5
guidance 12: quality 8.20 diversity 0.116 saturated 3/5
```

**What happens to diversity as guidance rises:** it collapses — 0.820 → 0.616 →
0.302 → 0.116 — while quality climbs 5.02 → 6.88 → 8.94 and peaks at guidance 8,
then falls back to 8.20: every image starts looking like the same image.

**What the flag at the highest level tells you:** the saturated flag fires only at
guidance 12, on 3 of the 5 rows and nowhere below — the classic burned-color signature
of pushing the guidance scale past the quality peak.
