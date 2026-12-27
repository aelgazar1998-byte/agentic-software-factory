# Session 5 live story: the shop bill

A course practical that a teacher plays live. The teacher presses Enter, and the
screen shows one step at a time: one thing per step, in plain words.

## The story

A small shop that sells kitchen tools gets 12 customer messages: refunds, delivery
problems, questions. Ten steps show the same work two ways - paying the AI for all
12, or running a free keyword rule first and paying the AI only for what is left -
and then the things that go wrong in real life: the AI is down (retry and fallback),
errors that deserve a retry and errors that do not, a refund paid twice because of a
retry (idempotency), and a money limit that stops before a call that could cross it.

## How to run

    bash doctor.sh     # check what the story needs
    bash go.sh         # play from step 1; press Enter for each step
    bash go.sh 5       # start at step 5

## What you need

- bash and python 3 (standard library only, nothing to install)
- Claude Code on this machine: the story calls the AI only through 00-shop-bill/ai.sh.
  Without an AI runner the AI steps say "no answer" in plain words and the story goes on.
- no API key in the folder: ai.sh uses the same runner as the course example
- step 7's second model is the plain `claude` command with your own sign-in

## Files

- 00-shop-bill/messages.json - 12 invented messages, 8 clear and 4 tricky, with the
  right label written by a person
- 00-shop-bill/prices.json - list price per million tokens (input, cached input, cache write,
  output) for GLM-5.3-Flash and Claude Haiku 5.5, with the day the prices were typed
- 00-shop-bill/out (made while playing) - the raw AI answers and the step results
