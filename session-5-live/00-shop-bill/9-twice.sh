#!/bin/bash
# 9-twice.sh -- the same refund twice: an idempotency number keeps it at one payment
cd "$(dirname "$0")" || exit 1
python3 pay9.py
