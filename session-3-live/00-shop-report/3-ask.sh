#!/bin/bash
# 3-ask.sh -- the AI answers the owner, step by step. It follows rule.txt if the file exists.
cd "$(dirname "$0")" && python3 -u agent.py
