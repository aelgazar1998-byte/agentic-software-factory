# t02 — one unit of measure before any comparison

The snapshot `data/image_prices_2026-11-16.csv` (PRACTICE DATA) holds four doors to the same images: a credit platform, the developer API, subscription plans, and one app that shows no number. Everything gets converted to one unit — USD per image — before any comparison.

## The script and its output

```python
import csv
rows=[r for r in csv.DictReader(l for l in open('data/image_prices_2026-11-16.csv') if not l.startswith('#'))]
out=[]; skipped=0
for r in rows:
    if r['unit']=='credits':
        p=float(r['credits_per_image'])*float(r['usd_per_credit'])
    elif r['place']=='plan':
        note=r['note']; usd=float(note.split(' USD')[0]); imgs=float(note.split('= ')[1].split(' ')[0])
        p=usd/imgs
    elif r['price_usd_per_image']:
        p=float(r['price_usd_per_image'])
    else:
        skipped+=1; continue
    out.append((p,r['place'],r['model'],r['resolution']))
out.sort()
for p,pl,m,res in out: print(f"{p:.3f}  {m} ({res}) via {pl}")
print(f"skipped (no number on the button): {skipped}")
mx,mn=out[-1][0],out[0][0]
print(f"cheapest: {out[0][1]} {out[0][2]} = ${mn:.3f}")
print(f"most expensive: {out[-1][1]} {out[-1][2]} = ${mx:.3f}")
print(f"gap: {mx:.3f} / {mn:.3f} = {mx/mn:.1f}x")
nbp=[o for o in out if o[2].startswith('Nano Banana Pro')]
print("Nano Banana Pro, all doors:")
for p,pl,m,res in sorted(nbp): print(f"  ${p:.3f} via {pl} ({res})")
print(f"platform 0.291 / api 0.134 = {0.291/0.134:.2f}x")
```

Ran from `sessions/16-creative-production-image-video-audio/`. Output:

```
0.003  Z Image Turbo (2K) via platform
0.034  Nano Banana 2.1 (1K) via api
0.045  GPT Image 2.5 Flare (2K) via platform
0.050  Nano Banana 2.1 (2K) via api
0.054  Plus plan - Nano Banana Pro sale (2K) via plan
0.098  Plus plan - Nano Banana Pro regular (2K) via plan
0.113  Nano Banana 2.1 (4K) via api
0.134  Nano Banana Pro (1K-2K) via api
0.150  Basic plan - Nano Banana Pro (2K) via plan
0.203  Seedream 5.0 Pro (2K) via platform
0.240  Nano Banana Pro (4K) via api
0.291  Nano Banana Pro (2K) via platform
skipped (no number on the button): 1
cheapest: platform Z Image Turbo = $0.003
most expensive: platform Nano Banana Pro = $0.291
gap: 0.291 / 0.003 = 97.0x
Nano Banana Pro, all doors:
  $0.134 via api (1K-2K)
  $0.240 via api (4K)
  $0.291 via platform (2K)
platform 0.291 / api 0.134 = 2.17x
```

## The three sentences

1. **One unit first.** Credits, monthly plans, and API list prices cannot be compared to each other — converted to the one unit (USD per image) the same picture costs 0.003 on Z Image Turbo (0.06 credits on the button) and 0.291 on Nano Banana Pro via the platform (5.82 credits on the button): a gap of 97.0x, and until conversion it was invisible.
2. **The Nano Banana Pro workload.** If the whole job runs on Nano Banana Pro, the platform door (0.291) is the worst one: the developer API asks 0.134 (2.17x cheaper), and the Plus plan lands at 0.098 (0.054 on sale) — the premium model does not mean the premium price.
3. **The row without a number.** Exactly 1 row was skipped: ChatGPT shows "limited or more" with no number on its generate button, and `company/tone.md` orders "never a number from your head" — so it stays out of the table until a real number exists.
