# m3 - hybrid retrieval: run both searches, fuse the ranks (RRF, k=60)

## Fusion of the timer question

    $ python3 tools/rrf.py "how to change the hour on my machine"

BM25 top 5:
  1. kb11-account.md          3.061
  2. kb12-ac-window.md        2.900
  3. kb03-warranty.md         2.277
  4. kb08-descaling.md        2.122
  5. kb09-fridge-noise.md     1.765
dense top 5:
  1. kb05-timer.md            0.810
  2. kb09-fridge-noise.md     0.795
  3. kb12-ac-window.md        0.577
  4. kb06-blender-care.md     0.544
  5. kb11-account.md          0.500
RRF fusion (k=60): rrf = 1/(60+bm25 rank) + 1/(60+dense rank)
  1. kb12-ac-window.md        rrf=0.0320  (bm25 rank 2, dense rank 3)
  2. kb11-account.md          rrf=0.0318  (bm25 rank 1, dense rank 5)
  3. kb05-timer.md            rrf=0.0315  (bm25 rank 6, dense rank 1)
  4. kb09-fridge-noise.md     rrf=0.0315  (bm25 rank 5, dense rank 2)
  5. kb08-descaling.md        rrf=0.0308  (bm25 rank 4, dense rank 6)
  6. kb03-warranty.md         rrf=0.0304  (bm25 rank 3, dense rank 9)
  7. kb06-blender-care.md     rrf=0.0297  (bm25 rank 11, dense rank 4)
  8. kb01-shipping.md         rrf=0.0296  (bm25 rank 7, dense rank 8)

## Fusion of the identifier question

    $ python3 tools/rrf.py "KB-403"

BM25 top 5:
  1. kb03-warranty.md         2.031
  2. kb01-shipping.md         0.000
  3. kb02-returns.md          0.000
  4. kb04-install-gas.md      0.000
  5. kb05-timer.md            0.000
dense top 5:
  1. kb01-shipping.md         0.000
  2. kb02-returns.md          0.000
  3. kb03-warranty.md         0.000
  4. kb04-install-gas.md      0.000
  5. kb05-timer.md            0.000
RRF fusion (k=60): rrf = 1/(60+bm25 rank) + 1/(60+dense rank)
  1. kb01-shipping.md         rrf=0.0325  (bm25 rank 2, dense rank 1)
  2. kb03-warranty.md         rrf=0.0323  (bm25 rank 1, dense rank 3)
  3. kb02-returns.md          rrf=0.0320  (bm25 rank 3, dense rank 2)
  4. kb04-install-gas.md      rrf=0.0312  (bm25 rank 4, dense rank 4)
  5. kb05-timer.md            rrf=0.0308  (bm25 rank 5, dense rank 5)
  6. kb06-blender-care.md     rrf=0.0303  (bm25 rank 6, dense rank 6)
  7. kb07-gas-safety.md       rrf=0.0299  (bm25 rank 7, dense rank 7)
  8. kb08-descaling.md        rrf=0.0294  (bm25 rank 8, dense rank 8)

## The hand computation for kb05-timer.md

bm25 rank 6, dense rank 1, k = 60:

    rrf = 1/(60+6) + 1/(60+1) = 0.0152 + 0.0164 = 0.0315

That matches the table (kb05-timer.md rrf=0.0315) - and two wrong articles
still sit above it: kb12-ac-window.md at 0.0320 and kb11-account.md at 0.0318.

One sentence on what fusion bought and what it cannot fix: RRF needs only the
ranks, not comparable scores (BM25 points and cosines are different spaces),
so it pulled kb05-timer.md from rank 6 up to rank 3 - but it can only fuse what
the retrievers saw, and in the identifier question the dense retriever scored
every document 0.000 and still emitted an alphabetical ranking, so the fusion
bet on that noise and put kb01-shipping.md (0.0325) ahead of the right answer
kb03-warranty.md (0.0323): fusion buys recall, not precision.

