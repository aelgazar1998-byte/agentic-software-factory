# t07 — the latency budget of a voice agent (idea 12)

Script run on `data/voice_pipeline.csv` (PRACTICE DATA):

```
engine ms 485
distributed 710 colocated 500 saved 210 pct 29.6
rtf 0.5
```

Worked out: the engine total is 120 + 30 + 200 + 135 = 485 ms. A distributed turn adds
3 hops × 75 ms = 225 ms of network → 710 ms. Co-located, the same 3 hops cost 3 × 5 ms
= 15 ms → 500 ms. Saved: 210 ms, which is 29.6% — about the 30% cut the lesson quotes
for putting the models in the same building as the orchestrator, with no model changed.

The TTS real-time factor: 10 s of audio rendered in 5 s of processing → RTF = 5/10
= 0.5, under 1, so the TTS never becomes the buffer.

**Which single component decides whether the agent feels human, and its budget:** the
LLM — its time to first token is the part of the turn you cannot hide from the caller,
and it must fit inside the roughly 300 ms human reply budget, which is why 200-300 ms
TTFT is the working range and 8-30 B parameters is the size ceiling that buys it.
