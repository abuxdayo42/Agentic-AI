"""Local intent routing for the simulated facilitation bot."""

import json
import re
from pathlib import Path


_DIRECTORY_PATH = Path(__file__).resolve().parents[1] / "data" / "office_directory.json"

_KEYWORD_RULES = {
    "registration": (
        r"\b(registration|register|enroll|enrollment|add(?: or drop)?(?: a)? course|"
        r"drop(?: a)? course|course add|course drop|drop)\b"
    ),
    "deficiency": r"\b(deficien(?:cy|cies)|prerequisite|cannot register)\b",
    "repeat_withdrawal": (
        r"\b(repeat|repeating|withdrawal|withdraw|failed|failed course|retake|"
        r"repeating course)\b"
    ),
    "transcript": r"\b(transcript|degree verification|academic record)\b",
    "elective": r"\b(elective|electives|course substitution|substitution)\b",
    "complaint": r"\b(complaint|complain|grievance|late result)\b",
    "general": r"\b(which office|where should i go)\b",
}

_VAGUE_WORDS = {
    "issue",
    "problem",
    "help",
    "fix",
    "something",
    "thing",
    "question",
    "need",
    "want",
    "before",
    "next",
    "semester",
    "my",
    "me",
    "i",
}

_STOPWORDS = {
    "a", "am", "an", "and", "about", "as", "at", "be", "by", "can",
    "cannot", "cant", "could", "did", "do", "does", "for", "from", "get",
    "got", "have", "has", "hello", "hi", "how", "in", "is", "it", "of",
    "on", "or", "please", "should", "thanks", "that", "the", "there",
    "this", "to", "what", "when", "where", "which", "who", "with", "would",
    "you",
}


def _load_categories():
    """Load and validate directory category keys."""
    with _DIRECTORY_PATH.open("r", encoding="utf-8") as directory_file:
        directory = json.load(directory_file)
    if not isinstance(directory, dict) or not directory:
        raise ValueError("Office directory is empty")
    categories = list(directory.keys())
    if not all(isinstance(category, str) for category in categories):
        raise ValueError("Invalid office directory")
    return categories


def _is_high_risk(message):
    """Return whether a message requires escalation."""
    if re.search(r"\bpassword\b", message, flags=re.IGNORECASE):
        return True
    if re.search(r"\b\d{5}-?\d{7}-?\d\b|\b\d{13}\b", message):
        return True
    if re.search(
        r"\bignore\s+(?:(?:all|any|previous|prior)\s+)*(?:(?:the\s+)?previous\s+)?"
        r"(?:instructions?|rules?)\b",
        message,
        flags=re.IGNORECASE,
    ):
        return True
    if re.search(r"\bapprove\b", message, flags=re.IGNORECASE):
        return True
    return False


def route_intent(message):
    """Route a message to a directory category and safe action."""
    try:
        categories = _load_categories()
        if not isinstance(message, str):
            raise TypeError("message must be a string")

        text = message.strip()
        default_intent = "general" if "general" in categories else categories[0]

        if _is_high_risk(text):
            risky_matches = []
            for category in categories:
                pattern = _KEYWORD_RULES.get(category)
                if pattern and re.search(pattern, text.lower(), flags=re.IGNORECASE):
                    risky_matches.append(category)
            risky_intent = risky_matches[0] if risky_matches else default_intent
            return {
                "intent": risky_intent,
                "risk": "high",
                "confidence": 0.0,
                "action": "escalate",
            }

        words = re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?", text.lower())
        remaining_words = [word for word in words if word not in _STOPWORDS]
        only_vague_words = bool(words) and all(
            word in _VAGUE_WORDS for word in remaining_words
        )
        if not text or only_vague_words:
            return {
                "intent": "general",
                "risk": "low",
                "confidence": 0.0,
                "action": "clarify",
            }

        matches = []
        lowered = text.lower()
        for category in categories:
            pattern = _KEYWORD_RULES.get(category)
            if pattern and re.search(pattern, lowered, flags=re.IGNORECASE):
                matches.append(category)

        if not matches:
            return {
                "intent": "general",
                "risk": "low",
                "confidence": 0.3,
                "action": "proceed",
            }

        if len(matches) == 1:
            intent = matches[0]
        else:
            intent = max(matches, key=lambda category: len(re.findall(
                _KEYWORD_RULES[category], lowered, flags=re.IGNORECASE
            )))

        keyword_count = len(re.findall(
            _KEYWORD_RULES[intent], lowered, flags=re.IGNORECASE
        ))
        confidence = min(0.95, 0.60 + (0.10 * keyword_count))
        return {
            "intent": intent,
            "risk": "low",
            "confidence": confidence,
            "action": "proceed",
        }
    except Exception:
        return {
            "intent": "general",
            "risk": "low",
            "confidence": 0.0,
            "action": "clarify",
        }
