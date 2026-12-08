# m2 - dense embeddings match the meaning, and stay silent on what they do not know

## BM25 on the paraphrase question

    $ python3 tools/bm25.py "how to change the hour on my machine"

BM25 (k1=1.5, b=0.75) over 12 docs | query: how to change the hour on my machine
rank  doc                        score
 1. kb11-account.md          3.061
 2. kb12-ac-window.md        2.900
 3. kb03-warranty.md         2.277
 4. kb08-descaling.md        2.122
 5. kb09-fridge-noise.md     1.765
 6. kb05-timer.md            1.211
 7. kb01-shipping.md         1.029
 8. kb02-returns.md          0.776
 9. kb04-install-gas.md      0.084
10. kb07-gas-safety.md       0.072
11. kb06-blender-care.md     0.072
12. kb10-price-match.md      0.068
docs scoring > 0: 12 of 12

## The toy dense model on the same question

    $ python3 tools/dense.py "how to change the hour on my machine"

dense (toy embedding model, cosine) over 12 docs | query: how to change the hour on my machine
rank  doc                        cosine
 1. kb05-timer.md            0.810
 2. kb09-fridge-noise.md     0.795
 3. kb12-ac-window.md        0.577
 4. kb06-blender-care.md     0.544
 5. kb11-account.md          0.500
 6. kb08-descaling.md        0.321
 7. kb04-install-gas.md      0.159
 8. kb01-shipping.md         0.125
 9. kb03-warranty.md         0.077
10. kb07-gas-safety.md       0.057
11. kb02-returns.md          0.000
12. kb10-price-match.md      0.000

## The same model on the identifier

    $ python3 tools/dense.py "KB-403"

query words the model does not know: kb-403
-> the query vector is empty; every similarity is 0.0
dense (toy embedding model, cosine) over 12 docs | query: KB-403
rank  doc                        cosine
 1. kb01-shipping.md         0.000
 2. kb02-returns.md          0.000
 3. kb03-warranty.md         0.000
 4. kb04-install-gas.md      0.000
 5. kb05-timer.md            0.000
 6. kb06-blender-care.md     0.000
 7. kb07-gas-safety.md       0.000
 8. kb08-descaling.md        0.000
 9. kb09-fridge-noise.md     0.000
10. kb10-price-match.md      0.000
11. kb11-account.md          0.000
12. kb12-ac-window.md        0.000

Two sentences: the dense model saw what the counter missed - it knows that
change ~ turn/move and hour ~ hours/clock/dial live on the same dimensions of
its vector space, so kb05-timer.md (which shares not one exact token with the
question) comes first at 0.810, while BM25 had ranked it rank 6 at 1.211 behind
kb11-account.md (3.061) which only shares the word "change". With the
identifier it does the honest opposite: it has never seen kb-403, so the query
vector is empty, every similarity is 0.000, and the model stays silent instead
of guessing - the blind spot of embeddings on rare terms and identifiers.

