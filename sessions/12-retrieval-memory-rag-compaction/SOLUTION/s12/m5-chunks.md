# m5 - chunks and their context: isolation, and the header that fixes it

## The cut

    $ python3 tools/chunk.py

file: company/policies.md  words: 269  chunk size: 45 words, overlap 8
chunks: 8
chunk-00 words 0-45: # Atlas Home Policies — Approved Version (2026-11) > A fictional company...
chunk-01 words 37-82: only official policy — any promise that breaks it = an error....
chunk-02 words 74-119: only (hygiene reasons, and in the closed carton). - cooking and gas...
chunk-03 words 111-156: promise a window longer than policy.** A promise does not create policy...
chunk-04 words 148-193: in `prices_us.csv` (US market) and `prices_uk.csv` (UK market). - Every page or...
chunk-05 words 185-230: Stock - Available to sell = on_hand − reserved. Units reserved for...
chunk-06 words 222-267: column** in any report or month close. ## 5) Shipping - Shipping...
chunk-07 words 259-269: counted at the same value as the order's forward shipping....

contextual retrieval: every chunk gets a header that says where it came from
header shape: "From company/policies.md - Atlas Home Policies — Approved Version (2026-11). This chunk is part of that document." 

## The chunk isolation problem, on chunk-02

chunk-02 opens with: "only (hygiene reasons, and in the closed carton). -
cooking and gas ovens: **7 days** - **no returns at all after gas
installation**." That first line is the MIDDLE of the personal-care bullet:
its "personal-care: **7 days**" lives at the end of chunk-01. Retrieved alone,
chunk-02 never says which document or which section it came from - a chunk
with a 7-days rule that could belong to anything.

## Retrieval against the chunks

    $ python3 tools/chunk.py --query "gas oven return window after installation"

file: company/policies.md  words: 269  chunk size: 45 words, overlap 8
chunks: 8
chunk-00 words 0-45: # Atlas Home Policies — Approved Version (2026-11) > A fictional company...
chunk-01 words 37-82: only official policy — any promise that breaks it = an error....
chunk-02 words 74-119: only (hygiene reasons, and in the closed carton). - cooking and gas...
chunk-03 words 111-156: promise a window longer than policy.** A promise does not create policy...
chunk-04 words 148-193: in `prices_us.csv` (US market) and `prices_uk.csv` (UK market). - Every page or...
chunk-05 words 185-230: Stock - Available to sell = on_hand − reserved. Units reserved for...
chunk-06 words 222-267: column** in any report or month close. ## 5) Shipping - Shipping...
chunk-07 words 259-269: counted at the same value as the order's forward shipping....

contextual retrieval: every chunk gets a header that says where it came from
header shape: "From company/policies.md - Atlas Home Policies — Approved Version (2026-11). This chunk is part of that document." 

retrieval against the chunks (BM25, k1=1.5 b=0.75) | query: gas oven return window after installation
 1. chunk-02  score=6.928  words=55
 2. chunk-06  score=1.731  words=55
 3. chunk-01  score=0.904  words=55
whole file would cost 269 words of context; the top chunk costs 55 - 4.9x smaller

## The contextual header

The tool proposes one header per chunk, prepended before indexing:

    "From company/policies.md - Atlas Home Policies - Approved Version (2026-11). This chunk is part of that document."

One sentence on what the header adds: provenance and title - the chunk becomes
self-contained (it knows where it came from), which is exactly what
contextual retrieval does for every chunk before embedding it.

