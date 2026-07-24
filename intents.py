"""
intents.py
----------
Lightweight natural-language intent parser.

Instead of exact keyword matching, this uses regex patterns that tolerate
free-form phrasing, e.g. "hey can you tell me what time it is" or
"what's the weather like in Paris" both resolve correctly.

Returns: (intent_name: str, entities: dict)
"""

import re

# Each intent has a list of regex patterns. Patterns may include one capture
# group for the "entity" (city, search query, reminder text, etc.)
_PATTERNS = {
    "exit":      [r"\b(exit|quit|goodbye|bye|stop listening|shut down)\b"],
    "greeting":  [r"\b(hello|hi there|hey assistant|hi assistant|good morning|good evening)\b"],
    "time":      [r"\bwhat.*time\b", r"\btell me the time\b", r"^time$", r"\bcurrent time\b", r"\btime is it\b"],
    "date":      [r"\bwhat.*date\b", r"\btoday.*date\b", r"\bwhat day is it\b"],
    "weather":   [r"\bweather\s*(?:like)?\s*(?:in|for|at)?\s*(.*)", r"\btemperature\s*(?:in|for|at)?\s*(.*)"],
    "search":    [r"\bsearch (?:the web )?for (.+)", r"\blook up (.+)", r"\bgoogle (.+)"],
    "reminder":  [r"\bremind me (?:to (.+?) )?in (\d+)\s*(second|minute|hour)s?",
                  r"\bset (?:a )?reminder (?:for )?(\d+)\s*(second|minute|hour)s?"],
    "email":     [r"\bsend (?:an )?email\b", r"\bcompose (?:an )?email\b"],
    "add_command": [r"\badd (?:a )?(?:custom )?command\b"],
    "question":  [r"^(?:who|what|when|where|why|how|which|is|does|do|can) .{3,}"],
}

# Order matters: more specific intents should be checked before generic ones
_INTENT_ORDER = ["exit", "greeting", "time", "date", "weather", "reminder",
                  "email", "add_command", "search", "question"]


def parse_intent(text: str):
    """
    Classify free-form text into an intent + extracted entity data.
    Returns a tuple: (intent_name or None, entities dict)
    """
    text = text.lower().strip()

    for intent in _INTENT_ORDER:
        for pattern in _PATTERNS[intent]:
            match = re.search(pattern, text)
            if match:
                entities = _extract_entities(intent, match)
                return intent, entities

    return None, {}


def _extract_entities(intent: str, match: re.Match) -> dict:
    """Pull structured data out of a regex match depending on the intent type."""
    if intent == "weather":
        city = (match.group(1) or "").strip()
        return {"city": city}

    if intent == "search":
        return {"query": match.group(1).strip()}

    if intent == "question":
        return {"query": match.group(0).strip()}

    if intent == "reminder":
        groups = match.groups()
        # Two pattern shapes possible: (task, amount, unit) or (amount, unit)
        if len(groups) == 3:
            task, amount, unit = groups
            return {"task": (task or "your reminder").strip(), "amount": int(amount), "unit": unit}
        else:
            amount, unit = groups
            return {"task": "your reminder", "amount": int(amount), "unit": unit}

    return {}
