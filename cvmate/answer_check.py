import re

from cvmate.chunker import find_numbers

BANNED_WORDS = ["strong", "extensive", "expert", "passionate", "deep", "solid"]


def check_numbers(answer, excerpts):
    source = "\n".join(excerpts)
    invented = find_numbers(answer) - find_numbers(source)
    return sorted(invented)


def check_banned_words(answer):
    text = answer.lower().replace("deep learning", "")
    return [w for w in BANNED_WORDS if re.search(rf"\b{w}\b", text)]
