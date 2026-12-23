# common.sh -- shared by the AI steps
source ./ai.sh
# --tools "" = the AI cannot open any file. --safe-mode = no extra settings from this computer.
ask() {  # ask <answer file> <rules> <message>
  echo "(the AI is thinking...)"
  if ai --safe-mode --tools "" --system-prompt "$2" -p "$3" > "$1" && [ -s "$1" ]; then
    echo
    echo "THE AI SAYS:"
    fold -s -w 72 "$1" | grep .
  else
    rm -f "$1"
    echo "The AI did not answer. Press Ctrl+C and run this step again."
    return 1
  fi
}
RULES_FILES="You answer customers of a kitchen shop. Use ONLY the notes in the message.
Answer in one or two short sentences of plain English, with no formatting.
End with the file you used, written like this: (from name.txt)
If the notes do not contain the answer, reply with exactly: not in our files
Never guess and never add anything that is not in the notes."
ask_with_notes() {  # ask_with_notes <answer file> <question file>
  local notes
  notes=$(python3 rag.py search "$2")
  ask "$1" "$RULES_FILES" "NOTES FROM OUR FILES:
$notes

CUSTOMER QUESTION: $(cat "$2")"
}
