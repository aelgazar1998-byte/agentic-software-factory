#!/usr/bin/env python3
"""check_s12 — scores the session 12 missions (retrieval and memory).

usage: python3 check_s12.py <path-to-your-s12-folder>

Every deliverable must exist, be non-empty, and hold the numbers and phrases
from the Answer standard of its mission in EXERCISE.md. Those numbers come
from real runs of the tools in sessions/12-retrieval-memory-rag-compaction/
tools/ over the practice KB (data/, invented for training) and the real repo
files — see SOLUTION/README.md for the exact commands and outputs.
Exit: 0 = all missions pass. 1 = a missing or empty folder, or any mission failed.
"""
import os
import re
import sys

# (mission label, file, [(regex on the whole text, what it proves)])
MISSIONS = [
    ("mission 1 (BM25 exact on identifiers)", "m1-bm25.md", [
        (r"kb03-warranty\.md", "the identifier query's top document"),
        (r"2\.031", "its BM25 score"),
        (r"1 of 12", "exactly one document scores above zero"),
        (r"policy_rules\.csv", "the company corpus top document"),
        (r"4\.805", "its BM25 score"),
        (r"3\.365", "policies.md second at 3.365"),
        (r"0\.000", "tone.md scores 0.000"),
        (r"3 of 4", "three of four company docs score above zero"),
        (r"(?i)count", "what BM25 counts (the words)"),
        (r"(?i)idf", "the idf weighting named"),
    ]),
    ("mission 2 (dense matches the meaning)", "m2-dense.md", [
        (r"kb11-account\.md", "BM25's wrong first place"),
        (r"3\.061", "its BM25 score"),
        (r"(?i)rank 6|rank6", "kb05-timer.md sat at BM25 rank 6"),
        (r"1\.211", "its BM25 score there"),
        (r"kb05-timer\.md", "dense's correct first place"),
        (r"0\.810", "its cosine"),
        (r"kb-403|KB-403", "the identifier the model does not know"),
        (r"0\.000", "every similarity 0.000 for the unknown word"),
    ]),
    ("mission 3 (RRF fuses the ranks)", "m3-rrf.md", [
        (r"\bk ?= ?60|k=60", "the smoothing constant k = 60"),
        (r"0\.0320", "kb12 tops the timer fusion at 0.0320"),
        (r"0\.0318", "kb11-account.md second at 0.0318"),
        (r"0\.0315", "kb05-timer.md fuses to 0.0315"),
        (r"1/\(60\+6\)|1/66", "the first fraction of the hand computation"),
        (r"1/\(60\+1\)|1/61", "the second fraction"),
        (r"0\.0152", "1/(60+6) = 0.0152"),
        (r"0\.0164", "1/(60+1) = 0.0164"),
        (r"kb01-shipping\.md", "the KB-403 fusion's wrong winner"),
        (r"0\.0325", "its fused score"),
        (r"0\.0323", "kb03-warranty.md close behind at 0.0323"),
        (r"(?i)recall", "fusion buys recall, not precision"),
    ]),
    ("mission 4 (the judge reads the pair)", "m4-rerank.md", [
        (r"kb04-install-gas\.md", "the judge's correct winner"),
        (r"(?i)rank 3|stage-1 rank 3|#3", "it came from stage-1 rank 3"),
        (r"(?i)rank 1|first", "to rank 1"),
        (r"3\.873", "its pair score"),
        (r"kb12-ac-window\.md", "the wrong-sense hit on the blender query"),
        (r"(?i)rank 2 to 5|2 to 5|2 → 5", "it fell from rank 2 to 5"),
        (r"5\.082", "kb06-blender-care.md's pair score"),
        (r"(?i)5 documents|top 5|5 candidates", "the judge only sees the 5 candidates"),
        (r"(?i)slow|no precomputation|run time", "why the judge is slow"),
    ]),
    ("mission 5 (chunks and their context)", "m5-chunks.md", [
        (r"269", "policies.md is 269 words"),
        (r"\b8\b", "it cuts into 8 chunks"),
        (r"chunk-02", "the isolated chunk named"),
        (r"6\.928", "its retrieval score"),
        (r"\b55\b", "the top chunk costs 55 words"),
        (r"4\.9", "4.9x smaller than the whole file"),
        (r"hygiene", "chunk-02's opening words quoted"),
        (r"company/policies\.md", "the header names the source file"),
        (r"(?i)provenance|where it came from|stand alone", "what the header adds"),
    ]),
    ("mission 6 (the eval set and the re-index)", "m6-eval.md", [
        (r"6/8", "bm25 6/8 at hit@1"),
        (r"5/8", "dense 5/8"),
        (r"8/8", "rrf 8/8 at hit@3 and rerank 8/8"),
        (r"kb12-ac-window\.md", "dense's confusion onto the AC article"),
        (r"24", "24 files registered in company/index.json"),
        (r"21", "21 current"),
        (r"offer-fryer-2026-10", "one of the three old files"),
        (r"prices_us_2026-05", "the second old file"),
        (r"claim-cl-0914", "the third old file"),
        (r"86%", "18 of 21 re-embedded at cutoff 2026-10-15"),
        (r"43%", "9 of 21 at cutoff 2026-11-15"),
        (r"(?i)measure on|your own questions|your own data|your questions", "measure before adopting"),
        (r"(?i)cached compute|cache", "embeddings are cached compute"),
    ]),
    ("mission 7 (the context budget and truncation)", "m7-context.md", [
        (r"\b25\b", "company/ is 25 files"),
        (r"209,?921", "about 209,921 tokens to read it all"),
        (r"45,?559", "the run trace is 45,559 bytes"),
        (r"12 spans", "log.jsonl holds 12 spans"),
        (r"15\.6", "the high-signal set is 15.6% of the trace"),
        (r"PASS", "the run check verdict"),
        (r"6,?554", "the practice trace: 6,554 chars"),
        (r"3\.1", "200 chars kept = 3.1%"),
        (r"6,?354", "6,354 chars stored outside"),
        (r"long_trace\.log\.mid", "the middle's id"),
        (r"(?i)True", "the round trip is True"),
        (r"(?i)compact", "compact when the same work continues"),
        (r"(?i)\bclear\b", "clear when the next task starts"),
    ]),
    ("mission 8 (the progress file)", "m8-progress.md", [
        (r"(?i)goal", "a Goal line"),
        (r"check_s12\.py", "the exact check command"),
        (r"(?i)resume", "a Resume section"),
        (r"(?i)\btodo\b", "status holds todo"),
        (r"(?i)\bdone\b", "status holds done"),
        (r"(?i)EXERCISE\.md", "read EXERCISE.md first"),
        (r"m1-bm25\.md|m1", "the missions table starts at mission 1"),
        (r"(?i)disk|window ends|survives", "why compaction cannot replace the file"),
    ]),
]


def main():
    if len(sys.argv) != 2:
        print("usage: python3 check_s12.py <your s12 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — no folder at %s — make your s12 folder first." % folder)
        return 1
    files = os.listdir(folder)
    if not any(f.endswith(".md") for f in files):
        print("FAIL — %s is empty — no deliverable files in it." % folder)
        return 1
    all_ok = True
    for title, fname, reqs in MISSIONS:
        path = os.path.join(folder, fname)
        if not os.path.isfile(path):
            print("FAIL — %s: missing %s" % (title, fname))
            all_ok = False
            continue
        text = open(path, encoding="utf-8", errors="replace").read()
        if not text.strip():
            print("FAIL — %s (%s): the file is empty" % (title, fname))
            all_ok = False
            continue
        missing = [what for pattern, what in reqs if re.search(pattern, text) is None]
        if missing:
            print("FAIL — %s (%s): missing %s" % (title, fname, "; ".join(missing)))
            all_ok = False
        else:
            print("PASS — %s (%s)" % (title, fname))
    if all_ok:
        print("all eight missions PASS — session 12 done.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
