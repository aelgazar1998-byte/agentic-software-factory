# Delegation: local engine (ollama-style) — zero API cost

A local server that speaks the Anthropic API (a shim in front of ollama / LM Studio / llama.cpp) lets the same runner drive models on your own machine. The `claude -p` CLI never talks to ollama directly — put the shim between them.

## Exact setup

```bash
# start your local shim, e.g. on port 8082, then:
export ANTHROPIC_BASE_URL="http://localhost:8082"
RUN_CLI_ANALYST="claude -p --model <local-model-tag>" python3 tools/run_line.py weekly-report
```

Permanent for a role — one line in `factory/models.conf`:

```
analyst=claude -p --model <local-model-tag>
```

`<local-model-tag>` = the tag your local server serves (an ollama tag like `llama3.1:8b` or whatever the shim exposes — look it up with `ollama list`, do not guess).

## When to use it

Offline work, air-gapped data that must not leave the machine, experiments where you refuse to spend tokens, and teaching the factory mechanics on the cheapest possible engine. Use it for **analyst** and **brief-check** first — mechanical jobs. A weak local model as **writer** will fail the checks in rounds (the factory measures that honestly in log.jsonl), and as **reviewer** it defeats the point of independent scrutiny.

## Cost note (USD)

$0 per token — you pay in electricity and wall-clock time. A local model is slower per role than a hosted one (a line takes minutes instead of seconds per role), and quality sits below the hosted mid tier: expect more FAIL rounds, each round fully logged with its resolved command in the `cli` field. Note the runner spawns one process per role with a 900 s timeout — a small model is fine; a large one on a laptop may time out.
