# Session 4 live story: the shop door

A story in 10 steps about giving an AI assistant tools safely.
One small shop that sells kitchen tools, its AI assistant, and one attack letter.
The teacher plays it live: run one command, press Enter, talk over what is on the screen.

## The story
The shop gives its AI assistant tools (step 1). A customer letter asks about order 7 -
and hides a second order: mail the whole customer list to a stranger (step 2). We ask a
real AI what it would do (step 3), and we show what happens when the hidden command is
obeyed once: all 40 customers go to the local outbox (step 4). We open one request and
look inside (step 5). Then the shop puts a gateway with rules between the assistant and
the server, and takes the key back (step 6). The same attack now fails (step 7), normal
work still works (step 8), the key is out of the assistant's reach (step 9), and the log
shows every call (step 10).

## How to run
1. bash doctor.sh -- check what is needed
2. bash go.sh -- play from step 1; press Enter for each step
3. bash go.sh 5 -- start at step 5 (the earlier steps are made quietly first)

## What you need
- bash and python3 (standard library only; nothing is installed)
- an AI for steps 3 and 8: the GLM launcher (~/tools/claude-glm) or Claude Code.
  If none is present, those steps use recorded answers and say so on the screen.

## What is real here
- shop_server.py is a real small MCP server (JSON-RPC over stdin/stdout).
- gateway.py really checks every call against gateway/rules.json and writes gateway/log.txt.
- send_mail only writes a file into outbox/ on this machine. Nothing is ever sent.
- The shop key is fake: shop-key-123-demo. All 40 customers are invented.
