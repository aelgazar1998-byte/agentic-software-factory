# m4 - the second look: a judge that reads query and document together

## The oven question, both stages

    $ python3 tools/rerank.py "how do I put my new oven in place"

stage 1 - RRF top 5 (the fast retrievers):
  1. kb06-blender-care.md     rrf=0.0325
  2. kb12-ac-window.md        rrf=0.0323
  3. kb04-install-gas.md      rrf=0.0318
  4. kb08-descaling.md        rrf=0.0305
  5. kb09-fridge-noise.md     rrf=0.0300
stage 2 - the judge reads query + doc together (only 5 docs, so it can afford to be slow):
  1. kb04-install-gas.md      pair=3.873  best sentence: KB-404 Gas appliance installation
  2. kb06-blender-care.md     pair=2.236  best sentence: KB-406 Blender care
  3. kb08-descaling.md        pair=2.236  best sentence: KB-408 Descaling the kettle and the coffee maker
  4. kb09-fridge-noise.md     pair=2.236  best sentence: KB-409 Fridge noises
  5. kb12-ac-window.md        pair=2.236  best sentence: A 9000 BTU unit suits openings up to 90 centimetres wide.
result: kb04-install-gas.md moved from stage-1 rank 3 to 1

## The blender question, both stages

    $ python3 tools/rerank.py "return window for a blender"

stage 1 - RRF top 5 (the fast retrievers):
  1. kb06-blender-care.md     rrf=0.0328
  2. kb12-ac-window.md        rrf=0.0323
  3. kb02-returns.md          rrf=0.0315
  4. kb09-fridge-noise.md     rrf=0.0308
  5. kb11-account.md          rrf=0.0308
stage 2 - the judge reads query + doc together (only 5 docs, so it can afford to be slow):
  1. kb06-blender-care.md     pair=5.082  best sentence: Blenders bought at a discount event follow a 14-day return period instead of the
  2. kb11-account.md          pair=4.536  best sentence: Closed orders cannot be edited; start a return instead.
  3. kb02-returns.md          pair=3.536  best sentence: KB-402 Returns and refunds
  4. kb09-fridge-noise.md     pair=3.536  best sentence: KB-409 Fridge noises
  5. kb12-ac-window.md        pair=3.536  best sentence: A 9000 BTU unit suits openings up to 90 centimetres wide.
result: unchanged

The trade-off sentence: the judge is slow because there is no precomputation -
it reads every query-document pair at run time (here: exact content-word
overlap plus cosine, sentence by sentence, the shape of a cross-encoder) - so
it only runs on the 5 candidates the fast stage already picked, and that is
where it earns its cost: it moved kb04-install-gas.md from stage-1 rank 3 to
rank 1 with pair score 3.873, past kb06 and kb12 which the fast stage had
above it, and on the blender question it pushed the wrong-sense hit
kb12-ac-window.md (window = air-conditioner opening) down from rank 2 to 5,
leaving kb06-blender-care.md first at 5.082.

