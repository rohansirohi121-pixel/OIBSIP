"""
qa_service.py
--------------
Answers general knowledge questions using the DuckDuckGo Instant Answer API
(free, no API key required). Falls back to a small local knowledge base for
common questions the API doesn't handle well.
"""

import requests

DDG_URL = "https://api.duckduckgo.com/"

# Local fallback knowledge base for common questions
_LOCAL_KB = {
    "who created python": "Python was created by Guido van Rossum and first released in 1991.",
    "what is python": "Python is a high-level, general-purpose programming language known for readability.",
    "what is the capital of france": "The capital of France is Paris.",
}


def answer_question(query: str) -> str:
    query_clean = query.strip().rstrip("?").lower()

    # Check local KB first (fast, no network dependency)
    if query_clean in _LOCAL_KB:
        return _LOCAL_KB[query_clean]

    try:
        response = requests.get(
            DDG_URL,
            params={"q": query, "format": "json", "no_html": 1, "skip_disambig": 1},
            timeout=6,
        )
        data = response.json()
    except requests.exceptions.RequestException:
        return "I couldn't reach the knowledge service to answer that."

    # DuckDuckGo's instant answer field, checked in order of usefulness
    if data.get("AbstractText"):
        return data["AbstractText"]
    if data.get("Answer"):
        return data["Answer"]
    if data.get("RelatedTopics"):
        first = data["RelatedTopics"][0]
        if isinstance(first, dict) and first.get("Text"):
            return first["Text"]

    return "I don't have a good answer for that one yet."
