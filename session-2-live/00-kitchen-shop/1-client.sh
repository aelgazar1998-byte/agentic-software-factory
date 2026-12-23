#!/bin/bash
# 1-client.sh -- show the client's message
cd "$(dirname "$0")" || exit 1
echo "MESSAGE FROM THE CLIENT"
echo
cat client.txt
