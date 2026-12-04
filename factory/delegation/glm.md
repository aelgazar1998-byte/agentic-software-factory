# Delegation: GLM — Anthropic-compatible endpoint

The `claude -p` CLI can point at any server that speaks the Anthropic API: set `ANTHROPIC_BASE_URL` + the token env, then change the role's line (or use the per-role env for one run).

## Exact setup

```bash
export ANTHROPIC_BASE_URL="https://api.z.ai/api/anthropic"    # Z.ai's Anthropic-compatible endpoint
export ANTHROPIC_AUTH_TOKEN="<your key from the provider console — never paste a real key in this repo>"
```

Send one role to GLM for a single run:

```bash
RUN_CLI_WRITER="claude -p --model glm-5.3-flash" python3 tools/run_line.py offer-page
```

Or make it permanent for a role — one line in `factory/models.conf`:

```
writer=claude -p --model glm-5.3-flash
```

`RUN_CLI_BRIEF_CHECK="..."` works too (dash → underscore, upper case).

## When to use it

High-volume lines where cost per token matters more than top-tier prose: analyst, brief-check, and writer on routine lines. **Do not** send the reviewer there if you want maximum scrutiny — the independence rule is about a different engine from the writer, which GLM satisfies, but capacity to judge fine policy differences should stay on the strongest model you have.

## Cost note (USD)

Z.ai list pricing at time of writing ≈ $0.03 per million input tokens **cached** vs ≈ $0.15 uncached for the flash tier — roughly 20× cheaper than opus input. The runner sends a fresh prompt per role (no cross-role cache reuse), so budget at the uncached rate. Verify current prices on the provider's pricing page before budgeting. Keep the key in your shell env or a git-ignored file — a key must never be committed.
