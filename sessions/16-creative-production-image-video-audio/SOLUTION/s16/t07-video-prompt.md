# t07 — the video prompt has an Audio field

## The real price, from the real file

```
$ grep "ATL-RF-001" company/prices_us.csv
ATL-RF-001,20990,2026-10-01
```

Atlas Digital Refrigerator 4.5 ft — approved price 20,990 USD, valid from 2026-10-01.
Source: company/prices_us.csv (row ATL-RF-001, price_usd 20990, valid_from 2026-10-01) · check: prices_us.csv ATL-RF-001 price_usd=20990.

## The prompt (structure: subject, then action, then style, then context — the Audio field is its own line)

```
Subject: a stainless steel refrigerator standing in a bright family kitchen.
Action: a father opens the door; cold air rolls out; he turns to the camera.
He says: cold that holds for years.
Style: clean commercial photography, soft morning daylight, true colors, no exaggeration.
Context: an Atlas Home kitchen; the end card holds the price only.
Audio: refrigerator hum, a door seal popping open, quiet kitchen ambience, no background music.
```

- Word count: `wc -w` on the prompt block = **70 words** — inside the guide's mid-range of about 80 words, where prompts stay precise.
- Tone: `company/tone.md` respected — short direct English, the spoken line makes no promise beyond policy ("cold that holds" describes the product; no "guaranteed forever"), and no exaggeration is written into the Style line itself.
- The price appears once, on the end card, with the Source line above — a number from a file, not from memory.

## The settings and the frames

- Output: **1080p**, **16:9**, cinematic style.
- **First frame** and **last frame** are generated first, as images, in the same tool — then both are handed over and the video is generated between them. The end card above is the last frame.
- Ingredients: **up to 3 images** — Nora's character reference sheet (mission 5) + the start frame. The sheet enters as an ingredient, not as decoration.
- The Audio field is explicit on its own line and ends with **no background music** — the sound is named (refrigerator hum, door seal, quiet ambience) instead of left to the model's mood.

## The structure, named

Subject (what stands there) → Action (what happens, plus the spoken line) → Style (how it looks) → Context (where, and what the end card holds) → Audio (what you hear, and what you must not hear). The same skeleton the FLUX.2 prompting guide teaches for images, extended with the two video-only fields: the dialogue line and the Audio field.
