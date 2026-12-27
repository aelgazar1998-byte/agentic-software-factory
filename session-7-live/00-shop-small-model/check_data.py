#!/usr/bin/env python3
"""check_data.py -- does the data hold up?
  report        the three good sets: counts, repeats, overlap with the test
  audit FILE    find planted problems in a copy (labels that no shop code uses, repeats)"""
import json, sys
from prompts import CODES


def load(path, text_key, label_key):
    rows = []
    for n, line in enumerate(open(path), 1):
        r = json.loads(line)
        # practice rows carry the prompt header; compare the message itself
        text = r.get(text_key, r.get("text", "")).split("Message: ")[-1]
        label = str(r.get(label_key, r.get("label", ""))).replace("<|im_end|>", "").strip()
        rows.append((n, text, label))
    return rows


def problems(rows):
    bad_labels, seen, dupes = [], {}, []
    for n, text, label in rows:
        if label not in CODES:
            bad_labels.append((n, label))
        if text in seen:
            dupes.append((n, seen[text]))
        else:
            seen[text] = n
    return bad_labels, dupes


def main():
    if sys.argv[1:2] == ["audit"]:
        rows = load(sys.argv[2], "prompt", "completion")
        bl, dp = problems(rows)
        print("Looking for labels the shop never uses, and for repeated lines...")
        if bl:
            ex = ", ".join(f"'{lb}'" for _, lb in bl[:3])
            more = f", +{len(bl) - 3} more" if len(bl) > 3 else ""
            print(f"  wrong labels: {len(bl)} found ({ex}{more})")
        else:
            print("  wrong labels: 0 found")
        if dp:
            print(f"  repeated lines: {len(dp)} found "
                  f"(line {dp[0][0]} is a copy of line {dp[0][1]})")
        else:
            print("  repeated lines: 0 found")
        print(f"found {len(bl) + len(dp)} of 10 planted problems")
        print("A real code on the wrong message passes this check.")
        print("To catch that, two people label the same 50 messages and compare.")
        return
    tr = load("data/train.jsonl", "prompt", "completion")
    va = load("data/valid.jsonl", "prompt", "completion")
    te = load("data/locked_test.jsonl", "text", "label")
    bl, dp = problems(tr + va + te)
    train_texts = [t for _, t, _ in tr]
    test_texts = [t for _, t, _ in te]
    shared = sum(1 for t in test_texts if any(t in p for p in train_texts))
    per = " ".join(f"{c}:{sum(1 for _, _, l in tr if l == c)}" for c in CODES)
    print(f"messages: practice {len(tr)}, validation {len(va)}, locked test {len(te)}")
    print(f"{len(dp)} repeated messages in all three sets together")
    print(f"{shared} messages shared between practice and test, checked word for word")
    print(f"labels per code in practice: {per}")
    print("every label is one of the 8 shop codes" if not bl else f"{len(bl)} labels are not shop codes")


if __name__ == "__main__":
    main()
