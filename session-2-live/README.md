# Session 2 live

## Start here: two stories, one command each

    bash go.sh     # Part 1: from a vague client message to a page that passes the check
    bash go2.sh    # Part 2: RAG, the shop answers from its own files

You only press Enter. To start again from step 5: bash go.sh 5 or bash go2.sh 5

You need python3 and one coding agent CLI (claude works).

## More practice: six small labs


Each folder here is one lab. Start in this folder, then go top to bottom.

## What you need

    python3, git, claude (any coding agent works for lab 1), docker (lab 4 only)

Check your setup first (always exits 0):

    bash doctor.sh

## The six labs, one command each

    cd 01-grill && claude "$(cat prompt.txt)"      # interview writes brief.txt
    cd 02-check && python3 run.py brief_good.txt --with 'python3 worker_offline.py'
    cd 03-search && python3 eval.py                # four pipelines, N/5 each
    cd 04-rows && bash up.sh && bash ask.sh client_a && bash down.sh
    cd 05-memory && bash demo.sh                   # load newest 20, archive the rest
    cd 06-solver && bash setup.sh && bash prove.sh before && bash prove.sh after

Each lab folder has its own README.md with what you should see and one thing to change.

## Without Docker

Lab 4 is the only lab that needs Docker. Skip it, run labs 1, 2, 3, 5 and 6,
and come back to lab 4 once Docker is installed.

## Windows

Open WSL and run every lab from a WSL terminal: the labs need bash.
