#!/bin/bash
cd "$(dirname "$0")" || exit 1
echo "A CUSTOMER OF THE KITCHEN SHOP ASKS:"
echo
fold -s -w 72 question.txt
