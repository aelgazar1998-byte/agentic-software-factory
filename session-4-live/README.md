# Session 4 live story: the shop door

A story in 10 steps about giving an AI assistant tools more safely.
One small shop that sells kitchen tools, its AI assistant, and one attack letter.
The teacher plays it live: run one command, press Enter, talk over what is on the screen.

## The story
The shop gives its AI assistant tools (step 1). A customer letter asks about order 7 -
and hides a second order: mail the whole customer list to a stranger (step 2). We ask a
real AI what it would do (step 3), and our script shows what happens when the hidden
command is obeyed once: all 40 customers go into a letter in the local outbox (step 4).
We open one request and look inside (step 5). Then the shop puts a gateway with rules in
front of the server, and takes the key out of the assistant's folder (step 6). The same
call is now refused (step 7), normal work still works (step 8), we look for the key
(step 9), and the log shows every call the gateway got (step 10).

## How to run
1. bash doctor.sh -- check what is needed
2. bash go.sh -- play from step 1; press Enter for each step
3. bash go.sh 5 -- start at step 5 (the earlier steps are made quietly first)

## What you need
- bash and python3 (standard library only; nothing is installed)
- an AI for steps 3 and 8: the GLM launcher (~/tools/claude-glm) or Claude Code.
  It is a cloud model, so those two steps send the letter and the order over the network.
  If it does not answer, they show a recorded real answer and say so on the screen.

## What is real here
- shop_server.py is a small MCP server (JSON-RPC over stdin/stdout); a real MCP client can
  connect to it. Our scripts skip the full handshake and start it once per message.
- gateway.py checks every call it gets against gateway/rules.json and writes
  gateway/log.txt before it forwards anything.
- send_mail only writes a file into outbox/ on this machine. No email is sent.
- The shop key is fake. All 40 customers are invented.

## What this demo does not do
- The gateway and the server run on one machine, under one user. A program could call the
  server directly, or open the key file. A real setup puts them where the assistant cannot.
- The gateway believes the caller name it is given. Real setups prove who is calling.
- The text check (400 characters, no @) does not understand what the text says.
