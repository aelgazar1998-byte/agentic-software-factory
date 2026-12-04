# Delegation: OpenRouter — one subscription, hundreds of engines

OpenRouter exposes an Anthropic-compatible endpoint, so the same `claude -p` CLI works — change the base URL and the model slug.

## Exact setup

```bash
export ANTHROPIC_BASE_URL="https://openrouter.ai/api"
export ANTHROPIC_AUTH_TOKEN="<your OpenRouter key — keep it out of the repo>"
RUN_CLI_REVIEWER="claude -p --model <vendor/model-slug>" python3 tools/run_line.py return-decision
```

Permanent for a role — one line in `factory/models.conf`:

```
reviewer=claude -p --model <vendor/model-slug>
```

Model slugs are on openrouter.ai/models (they change often — look the slug up there, do not copy one from memory). Any role can go this way; mix engines per role freely, e.g. analyst on a cheap slug, reviewer on the strongest one — the independence rule only demands the reviewer not be the **same** engine as the writer.

## When to use it

Experimenting with engines per role without new contracts; overflow when a primary provider rate-limits; one-off comparisons for RESULTS.md (same line, different engine, same acceptance).

## Cost note (USD)

Pay per token, marked up slightly over the raw provider price; most providers on OpenRouter also bill per-request credit. Budget rule: check the per-model USD price on the model's page, multiply by your token estimate, and remember a full line = 3–6 role calls. The runner logs every role's resolved command in `log.jsonl` (`cli` field), so a cost experiment leaves an auditable trail.
