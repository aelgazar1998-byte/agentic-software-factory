# Session 3 live labs: one agent, a team, and a database

Five small labs. Each one shows a failure, then the thing that catches it.
Everything runs on your machine with fictional data. No API key and no paid account.

## Get the files

```bash
git clone --depth 1 https://github.com/aelgazar1998-byte/agentic-software-factory.git ~/asf && cp -R ~/asf/session-3-live ~/session-3-live
```

## Check your machine

```bash
cd ~/session-3-live && bash doctor.sh
```

You need Python 3 for labs 1, 3, 4 and 5, and Docker for labs 2 and 5.

## Start here: one story, about 15 minutes

A shop owner asks one question: what was our revenue in December? Python 3 and Claude Code are enough, no Docker.

```bash
cd ~/session-3-live/00-shop-report && bash 0-start.sh
```

Then run, in this order: `1-owner.sh`, `2-orders.sh`, `3-ask.sh`, `4-three.sh`, `5-rule.sh`, `6-check.sh`, `3-ask.sh`, `6-check.sh`, `7-break.sh`, `6-check.sh`, `8-delete.sh`.

## The labs (extra practice)

| Lab | What you watch | What catches the failure |
| --- | --- | --- |
| 01-agent-loop | A model asks, the code runs it, the answer comes back. Then a stuck model asks forever. | a turn limit |
| 02-read-only | An agent role counts orders, then tries to delete them. | a database role with SELECT only |
| 03-schema | A perfect looking answer with a wrong number. | the answer carries its SQL, and the code runs it again |
| 04-team | Two workers write one file and about half the lines vanish, with no error. | one writer per file, a written handoff |
| 05-one-meaning | The word "revenue" gives three numbers. | one written definition the code turns into SQL |

Every folder has its own README with the commands, the expected output and one thing to change.

## Use your own model

Labs 1 and 5 use a small script in the place of the model, so they are free and give the same result every time.
In lab 1, leave out `--model` and `agent.py` calls `claude -p` with your own Claude Code login, which uses real tokens.

## Homework

Pick one word from your own work, such as revenue or active customer. Ask three colleagues what it means.
Write down the answers, then write one definition and the name of its owner.
