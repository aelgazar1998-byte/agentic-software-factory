"""prompts.py -- the two prompts every part of the story uses. One place, one wording.
SHORT: the codes, no meanings (steps 2 and 8, and the training messages).
FULL: the codes with their meanings (step 3, the honest rival of training).
The chat template is applied by the tokenizer itself, so training and the exam
always see the exact same text."""

MODEL = "mlx-community/Qwen2.5-1.5B-Instruct-4bit"

CODES = ["RF-1", "RF-2", "DL-1", "DL-2", "DM-1", "DM-2", "PR-1", "OT-1"]

MEANING = {
    "RF-1": "refund before delivery", "RF-2": "refund after delivery",
    "DL-1": "late delivery", "DL-2": "wrong address",
    "DM-1": "broken on arrival", "DM-2": "broken later",
    "PR-1": "price question", "OT-1": "anything else",
}

SHORT = (
    "You label a customer message of a small kitchen-tools shop with one code.\n"
    "Codes: RF-1 RF-2 DL-1 DL-2 DM-1 DM-2 PR-1 OT-1\n"
    "Reply with the code only, nothing else.\n\nMessage: "
)

FULL = (
    "You label a customer message of a small kitchen-tools shop with one code.\n"
    "The codes and their meanings:\n"
    + "\n".join(f"{c}: {MEANING[c]}" for c in CODES) + "\n"
    "Reply with the code only, nothing else.\n\nMessage: "
)
