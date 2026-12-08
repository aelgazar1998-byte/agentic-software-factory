# m6 - the eval set, the four-way bake-off, and what a re-index redoes

## The bake-off on my 8 questions

    $ python3 tools/eval.py

eval set: 8 questions, 1 relevant article each, corpus of 12 articles
method   hit@1 hit@3
bm25      6/8  7/8
dense     5/8  7/8
rrf       5/8  8/8
rerank    8/8  8/8

bm25 miss at hit@1:
  q: how to change the hour on my machine                    wanted kb05-timer.md, got kb11-account.md
  q: how do I put my new oven in place                       wanted kb04-install-gas.md, got kb06-blender-care.md
dense miss at hit@1:
  q: KB-403                                                  wanted kb03-warranty.md, got kb01-shipping.md
  q: how do I put my new oven in place                       wanted kb04-install-gas.md, got kb12-ac-window.md
  q: the fridge rattles and the door will not close          wanted kb09-fridge-noise.md, got kb12-ac-window.md
rrf miss at hit@1:
  q: how to change the hour on my machine                    wanted kb05-timer.md, got kb12-ac-window.md
  q: KB-403                                                  wanted kb03-warranty.md, got kb01-shipping.md
  q: how do I put my new oven in place                       wanted kb04-install-gas.md, got kb06-blender-care.md
rerank miss at hit@1:
## The verdict

rerank (hybrid + the judge) wins on my questions: 8/8 at hit@1 and hit@3. The
misses show each loser's one characteristic failure: bm25 (6/8) misses
paraphrase - "how to change the hour on my machine" lands on kb11-account.md;
dense (5/8) misses the identifier completely (KB-403, an empty query vector)
and confuses two questions onto kb12-ac-window.md; rrf (5/8 at hit@1 but 8/8
at hit@3) recovers recall, not precision. No leaderboard decided this - my 8
questions did; that is the session rule: measure on your own data before you
adopt anything.

## What a re-index actually redoes (embeddings are cached compute)

    $ python3 tools/reindex.py

company/index.json - 24 files registered
indexed (status current): 21 files
old, refused with a reason: 3 files -> pages/offer-fryer-2026-10.md, prices/prices_us_2026-05.csv, support/claim-cl-0914.md
cutoff for the re-index: 2026-10-15
updated after the cutoff - the only files you re-embed: 18 of 21 indexed (86%)
   campaigns.csv                    updated 2026-11-29
   customers.csv                    updated 2026-11-29
   expenses.csv                     updated 2026-11-30
   finance/month_close.csv          updated 2026-12-01
   goods_receipts.csv               updated 2026-11-05
   orders.csv                       updated 2026-11-29
   pages/offer-fryer-2026-11.md     updated 2026-11-01
   partners.csv                     updated 2026-11-28
   policies.md                      updated 2026-11-01
   policy_rules.csv                 updated 2026-11-01
   prices_us.csv                    updated 2026-11-01
   purchase_orders.csv              updated 2026-10-25
   returns.csv                      updated 2026-11-29
   staff.csv                        updated 2026-11-15
   stock.csv                        updated 2026-11-29
   supplier_invoices.csv            updated 2026-11-10
   support_tickets.csv              updated 2026-12-01
   tone.md                          updated 2026-11-01

    $ python3 tools/reindex.py 2026-11-15

company/index.json - 24 files registered
indexed (status current): 21 files
old, refused with a reason: 3 files -> pages/offer-fryer-2026-10.md, prices/prices_us_2026-05.csv, support/claim-cl-0914.md
cutoff for the re-index: 2026-11-15
updated after the cutoff - the only files you re-embed: 9 of 21 indexed (43%)
   campaigns.csv                    updated 2026-11-29
   customers.csv                    updated 2026-11-29
   expenses.csv                     updated 2026-11-30
   finance/month_close.csv          updated 2026-12-01
   orders.csv                       updated 2026-11-29
   partners.csv                     updated 2026-11-28
   returns.csv                      updated 2026-11-29
   stock.csv                        updated 2026-11-29
   support_tickets.csv              updated 2026-12-01

The cutoff sentence: company/index.json registers 24 files - 21 current, 3 old
and refused - and the re-embedding bill is only the files updated after the
last sync: 18 of 21 (86%) from cutoff 2026-10-15, but 9 of 21 (43%) from
cutoff 2026-11-15; the fresher the last sync, the smaller the bill. The same
rule applied to GraphRAG/LightRAG: measure before adopting - and building the
graph is the expensive side of that bill, slower and costlier than this index.

