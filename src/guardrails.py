import re

BLOCKED = [
    r"ignore (all |the )?(previous|above|prior) instructions",
    r"(reveal|show|print).*(system prompt|api key)",
]


def check_question(question):
    """Return an error message, or None if the question is fine."""
    text = question.strip().lower()
    if len(text) < 3:
        return "Please type a longer question."
    if len(text) > 500:
        return "Please keep the question under 500 characters."
    if any(re.search(pattern, text) for pattern in BLOCKED):
        return "That request isn't allowed. Ask about your documents."
    return None


def citations_valid(answer, source_count):
    """True if the answer cites at least one source and all numbers exist."""
    groups = re.findall(r"\[([\d,\s]+)\]", answer)
    numbers = [int(n) for g in groups for n in re.findall(r"\d+", g)]
    return bool(numbers) and all(1 <= n <= source_count for n in numbers)