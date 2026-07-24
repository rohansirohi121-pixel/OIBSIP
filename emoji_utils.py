"""
emoji_utils.py
--------------
Converts common emoji shortcodes (e.g. :smile:) into Unicode emoji characters.
"""

import re

SHORTCODE_MAP = {
    ":smile:": "😄",
    ":laughing:": "😆",
    ":heart:": "❤️",
    ":thumbsup:": "👍",
    ":thumbsdown:": "👎",
    ":sad:": "😢",
    ":fire:": "🔥",
    ":wave:": "👋",
    ":eyes:": "👀",
    ":100:": "💯",
    ":tada:": "🎉",
    ":thinking:": "🤔",
    ":joy:": "😂",
    ":wink:": "😉",
    ":clap:": "👏",
}

_PATTERN = re.compile("|".join(re.escape(code) for code in SHORTCODE_MAP.keys()))


def render_emoji(text: str) -> str:
    """Replace any recognized :shortcode: occurrences with their emoji character."""
    return _PATTERN.sub(lambda m: SHORTCODE_MAP[m.group(0)], text)
