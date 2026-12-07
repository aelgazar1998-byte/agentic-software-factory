# t01 — the model sees IDs, not letters (idea 1)

Command run from the repo root:

```
python3 sessions/09-models-local-finetuning/tools/tiny_bpe.py company/tone.md --merges 60 --probe "returns policy"
```

Full output:

```
corpus file: company/tone.md
corpus chars: 499   words: 85   utf-8 bytes: 505
raw byte tokens (the starting point, one token per byte): 505
merges learned: 60
vocab size: 316 = 256 byte tokens + 60 learned merges
corpus tokens after BPE: 282
compression: 1.77 chars per token (a byte-level start is 1.00)
first 5 merges (left token + right token -> new id, times it occurred):
  1) 's' (id 115) + ' ' (id 32) -> id 256   count 10
  2) ' ' (id 32) + 'a' (id 97) -> id 257   count 9
  3) 'e' (id 101) + 'r' (id 114) -> id 258   count 8
  4) 'o' (id 111) + 'm' (id 109) -> id 259   count 8
  5) ' ' (id 32) + 'n' (id 110) -> id 260   count 7
probe text: "returns policy"
probe ids: [265, 116, 117, 114, 110, 256, 112, 111, 108, 105, 99, 121]
probe tokens: 12   pieces: 're'|'t'|'u'|'r'|'n'|'s '|'p'|'o'|'l'|'i'|'c'|'y'
```

## What this proves

1. The model does not see letters. After training, the probe "returns policy" is the ID
   sequence [265, 116, 117, 114, 110, 256, ...] — 12 token IDs in a 316-token
   vocabulary, pieces shown as 're'|'t'|'u'|'r'|... All the model ever handles is IDs.
2. The vocabulary is built, not given: 256 byte tokens + 60 learned merges = 316.
   The first merges are the most frequent pairs in this file ('s'+' ' happened 10 times).
   A production tokenizer does the same thing on the whole internet and ends with a
   vocabulary of about 100,277 tokens.
3. Context and cost are counted in tokens, not words: this 85-word file is 505 raw bytes
   but 282 tokens after BPE (1.77 chars per token). Any context-window or price math
   that counts words is wrong from the first line.
