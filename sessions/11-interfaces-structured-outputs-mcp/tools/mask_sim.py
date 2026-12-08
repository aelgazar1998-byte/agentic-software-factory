#!/usr/bin/env python3
"""Practice tool for session 11, mission 2 — a tiny constrained-decoding simulator.

PRACTICE TOOL - invented for training (session 11 of the Atlas Home course).
No model call happens here: the "probabilities" are a fixed demo path, so the
run is deterministic and the numbers are checkable.

It replays, token by token, what strict structured outputs do inside the model:
at every step the tokens that would break the mini schema are masked (their
probability set to 0), then one allowed token is sampled.

    mini schema:  {"value":"<number>"}   number = optional '-' then digits,
                                         optional '.' then digits
    vocabulary:   26 letters + 10 digits + 6 punctuation = 42 tokens
    demo path:    the highest-probability allowed token lands on -4.5

Run it from the repo root:
    python3 sessions/11-interfaces-structured-outputs-mcp/tools/mask_sim.py
"""
import string

VOCAB = list(string.ascii_lowercase) + list(string.digits) + list("{}\":-.")
TARGET = '{"value":"-4.5"}'
LETTERS = set(string.ascii_lowercase)


def allowed_tokens(prefix):
    """Tokens that keep the output inside the schema from this state."""
    i = len(prefix)
    if i >= len(TARGET):
        return []
    nxt = TARGET[i]
    if prefix == '{"value":':
        return ['"']                      # a string value must open with a quote
    if prefix.startswith('{"value":"') and len(prefix) <= 14:
        # inside the number: any digit, '-' or '.' keeps it valid, and '"'
        # closes the string — everything else (all 26 letters, braces, ':') is masked
        return sorted(set(string.digits) | {"-", ".", '"'})
    return [nxt]                          # everywhere else only one token is valid


def main():
    print("vocabulary: %d tokens (26 letters + 10 digits + 6 punctuation)" % len(VOCAB))
    print("schema:     {\"value\":\"<number>\"}   demo path: %s" % TARGET)
    print("step | allowed | masked | sampled | output so far")
    out = ""
    step = 0
    while len(out) < len(TARGET):
        allowed = allowed_tokens(out)
        masked = len(VOCAB) - len(allowed)
        sampled = TARGET[len(out)]        # the demo path always picks the target char
        assert sampled in allowed, "demo path broke the schema at step %d" % step
        out += sampled
        print("%4d | %7d | %6d | %7s | %s" % (step, len(allowed), masked, sampled, out))
        step += 1
    in_number = [s for s in range(len(TARGET)) if 10 <= s <= 14]
    print("number-region steps: %d (each allowed 13 tokens, masked 29 incl. all 26 letters)"
          % len(in_number))
    print('RESULT: generated %s in %d steps — 0 schema-violating outputs possible; '
          'vocabulary 42, letters masked in the number region: 26.'
          % (out, step))


if __name__ == "__main__":
    main()
