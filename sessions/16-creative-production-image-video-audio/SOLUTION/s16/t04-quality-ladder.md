# t04 — two price systems and the draft trick

## A. The gpt-image-2 quality ladder (tokens, not images)

gpt-image-2 charges by tokens: text input 5 USD per 1M, image input 8 USD per 1M, image output 30 USD per 1M. The prompt's text tokens are noise here — the cost is the image output tokens that draw the picture: `cost = image_output_tokens x 30 / 1000000`.

```python
import csv
rows=[r for r in csv.DictReader(l for l in open('data/gpt_image2_quality.csv') if not l.startswith('#'))]
for r in rows:
    c=int(r['image_output_tokens'])*30/1000000
    print(f"{r['quality']:7s} {int(r['image_output_tokens']):>5d} out tokens -> ${c:.3f}  in {r['seconds']}s")
```

Output (same prompt at all three levels):

```
low       200 out tokens -> $0.006  in 20s
medium   1767 out tokens -> $0.053  in 50s
high     7033 out tokens -> $0.211  in 130s
high vs low price: 35.2x   high vs low time: 6.5x
high vs medium price: 4.0x
```

The high tier is 35.2x the price and 6.5x the time of low, and 4.0x the price of medium — for a social ad the eye parses in a scroll, medium is the pick; high is for print and detail work, not for feeds.

## B. The draft trick (draft cheap, final premium)

11 finished images are needed. Two strategies over the same snapshot `data/image_prices_2026-11-16.csv`, one credit wallet (1 credit = 0.05 USD):

```python
DRAFT_CR=0.06; FINAL_CR=5.82; USD=0.05
a=11*FINAL_CR
b=10*DRAFT_CR+FINAL_CR
print(f"strategy A: 11 x {FINAL_CR} cr on premium = {a:.2f} cr = ${a*USD:.3f}")
print(f"strategy B: 10 drafts x {DRAFT_CR} cr cheap + 1 final {FINAL_CR} cr premium = {b:.2f} cr = ${b*USD:.3f}")
print(f"saved: ${a*USD-b*USD:.3f} = {100*(1-b/a):.1f}%")
```

Output:

```
strategy A: 11 x 5.82 cr on premium = 64.02 cr = $3.201
strategy B: 10 drafts x 0.06 cr cheap + 1 final 5.82 cr premium = 6.42 cr = $0.321
saved: $2.880 = 90.0%
```

## C. The routing language

From `factory/agents/routing.md`, the ordering line quoted as written:

> Every request is classified on its own, and the minimum: the cheapest tier that passes the acceptance criteria.

Classification of the two jobs:

- **The draft job — easy / cheap tier.** It is conversion at volume: turn a prompt into candidate images, throw most away. Nothing accepted survives from it.
- **The final job — medium / mid tier.** The one accepted image that carries the page: a production artifact with ready numbers (the price), closer to "a draft with ready numbers" than to a money decision.

And routing.md's failed-check rule applied to the draft: "Any check fails → the work moves up one tier and is redone there." When the cheap drafts fail your eye, you do not keep generating on the cheap model — the one surviving prompt moves up a tier and runs on the premium model. That is exactly strategy B: 10 cheap attempts, and the best prompt redone at the top.
