# Lab 3: measure four searches

Goal: see four retrieval pipelines scored on the same 5 questions, so every claimed gain is a number you watched happen. These are 14 small teaching files; other files give other winners.

## Run it

    cd 03-search
    python3 eval.py

Nothing to install: Python 3.9 standard library only.

## What you should see (real run, 2026-12-19)

    raw     2/5
    +context 4/5
    +fusion  4/5
    +rerank  5/5
    raw missed: How much is delivery? (want shipping.txt, got (none))
    raw missed: How much was invoice INV-2041? (want invoice-2041.txt, got (none))
    raw missed: How do I season and clean a rusty pan? (want cookware-care.txt, got cooking-classes.txt)
    +context missed: How do I season and clean a rusty pan? (want cookware-care.txt, got cooking-classes.txt)
    +fusion missed: How do I season and clean a rusty pan? (want cookware-care.txt, got cooking-classes.txt)

Read the misses, not just the scores: raw is blind to titles (Q2, Q3 retrieve nothing) and trusts a short dense doc over the thorough one (Q5). +context indexes the title too and fixes Q2/Q3. +fusion (RRF k=60) holds the gains. +rerank (term overlap on the top 5) fixes Q5, which no BM25 variant could.

## Change one thing and try

Set RRF_K = 5 instead of 60 in eval.py and rerun: watch whether +fusion still agrees with +context, and why a small k trusts rank 1 more.
