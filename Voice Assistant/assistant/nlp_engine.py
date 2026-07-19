"""
nlp_engine.py
-------------
A lightweight, dependency-free natural-language understanding layer.

Rather than a full ML classifier (overkill for a desktop assistant and a
source of unpredictable behaviour), intents are matched using ordered
regex/keyword rules. This is easy to reason about, easy to extend, and
fast. Entity extraction (city names, email addresses, durations, etc.) is
done with small dedicated helper functions.

Swap-in point for growth: replace `IntentMatcher.parse` internals with a
call to spaCy, an LLM API, or a trained classifier while keeping the same
NLUResult contract, and nothing else in the app needs to change.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Pattern, Tuple


@dataclass
class NLUResult:
    intent: str
    entities: Dict[str, str] = field(default_factory=dict)
    raw_text: str = ""
    confidence: float = 1.0


# --- Entity extraction helpers -------------------------------------------

_EMAIL_RE = re.compile(r"[\w\.\+\-]+@[\w\-]+\.[\w\.\-]+")
_DURATION_RE = re.compile(
    r"(\d+)\s*(second|minute|hour|day)s?", re.IGNORECASE
)


def extract_email(text: str) -> Optional[str]:
    match = _EMAIL_RE.search(text)
    return match.group(0) if match else None


def extract_duration_seconds(text: str) -> Optional[int]:
    """Parses phrases like '10 minutes' or '2 hours' into seconds."""
    match = _DURATION_RE.search(text)
    if not match:
        return None
    amount, unit = int(match.group(1)), match.group(2).lower()
    multiplier = {"second": 1, "minute": 60, "hour": 3600, "day": 86400}[unit]
    return amount * multiplier


def extract_city(text: str) -> Optional[str]:
    """Extracts a city name following 'in' or 'for' (e.g. 'weather in Chennai')."""
    match = re.search(r"\b(?:in|for|at)\s+([A-Za-z\s]+)$", text.strip(), re.IGNORECASE)
    if match:
        return match.group(1).strip().title()
    return None


def extract_search_query(text: str, trigger_words: List[str]) -> str:
    """Strips a leading trigger phrase off a search/knowledge command."""
    stripped = text
    for phrase in sorted(trigger_words, key=len, reverse=True):
        pattern = re.compile(re.escape(phrase), re.IGNORECASE)
        stripped = pattern.sub("", stripped, count=1)
    return stripped.strip(" ?.!")


def extract_device_and_state(text: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Parses smart-home commands like 'turn on the living room light' or
    'set thermostat to 70'. Returns (device_name, state_or_value).
    """
    text_lower = text.lower()

    temp_match = re.search(r"(?:set\s+)?(thermostat|temperature)\s*(?:to)?\s*(\d+)", text_lower)
    if temp_match:
        return "thermostat", temp_match.group(2)

    onoff_match = re.search(r"turn\s+(on|off)\s+(?:the\s+)?(.+)", text_lower)
    if onoff_match:
        state, device = onoff_match.group(1), onoff_match.group(2).strip()
        return device, state

    return None, None


# --- Intent rules ---------------------------------------------------------
# Each rule: (intent_name, [regex patterns tested against lowercased text])
_INTENT_RULES: List[Tuple[str, List[Pattern]]] = [
    ("greet", [re.compile(r"\b(hello|hi|hey)\b")]),
    ("farewell", [re.compile(r"\b(bye|goodbye|exit|quit|stop)\b")]),
    ("tell_time", [
        re.compile(r"\bwhat('?s| is)?\s+(the\s+)?time\b"),
        re.compile(r"\bwhat\s+time\s+is\s+it\b"),
        re.compile(r"\bcurrent time\b"),
    ]),
    ("tell_date", [
        re.compile(r"\bwhat('?s| is)?\s+(the\s+)?date\b"),
        re.compile(r"\btoday'?s date\b"),
    ]),
    ("get_weather", [re.compile(r"\bweather\b"), re.compile(r"\btemperature\b.*\b(in|at)\b")]),
    ("send_email", [re.compile(r"\bsend\s+(an\s+)?email\b"), re.compile(r"\bemail\s+to\b")]),
    ("set_reminder", [re.compile(r"\bremind me\b"), re.compile(r"\bset\s+a?\s*reminder\b")]),
    ("smart_home", [re.compile(r"\bturn\s+(on|off)\b"), re.compile(r"\bset\s+(the\s+)?(thermostat|temperature)\b")]),
    ("web_search", [re.compile(r"\bsearch\s+(the\s+web\s+)?for\b"), re.compile(r"\bgoogle\b")]),
    ("knowledge_query", [
        re.compile(r"^(who|what|when|where|why|how)\b"),
        re.compile(r"\btell me about\b"),
    ]),
    ("help", [re.compile(r"\bhelp\b"), re.compile(r"\bwhat can you do\b")]),
]


class IntentMatcher:
    """Rule-based intent classifier with pluggable custom rules."""

    def __init__(self) -> None:
        self._rules: List[Tuple[str, List[Pattern]]] = list(_INTENT_RULES)

    def add_rule(self, intent: str, patterns: List[str]) -> None:
        """Allows plugins to register new custom intents at runtime."""
        compiled = [re.compile(p, re.IGNORECASE) for p in patterns]
        self._rules.insert(0, (intent, compiled))  # custom rules take priority

    def parse(self, text: str) -> NLUResult:
        clean_text = text.strip()
        lowered = clean_text.lower()

        for intent, patterns in self._rules:
            if any(p.search(lowered) for p in patterns):
                entities = self._extract_entities(intent, clean_text)
                return NLUResult(intent=intent, entities=entities, raw_text=clean_text)

        return NLUResult(intent="unknown", raw_text=clean_text, confidence=0.0)

    @staticmethod
    def _extract_entities(intent: str, text: str) -> Dict[str, str]:
        entities: Dict[str, str] = {}

        if intent == "get_weather":
            city = extract_city(text)
            if city:
                entities["city"] = city

        elif intent == "send_email":
            email = extract_email(text)
            if email:
                entities["to"] = email
            body_match = re.search(r"saying\s+(.+)$", text, re.IGNORECASE)
            if body_match:
                entities["body"] = body_match.group(1).strip()

        elif intent == "set_reminder":
            seconds = extract_duration_seconds(text)
            if seconds:
                entities["seconds"] = str(seconds)
            message_match = re.search(r"remind me to\s+(.+?)(?:\s+in\s+\d+.*)?$", text, re.IGNORECASE)
            if message_match:
                entities["message"] = message_match.group(1).strip()

        elif intent == "smart_home":
            device, state = extract_device_and_state(text)
            if device:
                entities["device"] = device
            if state:
                entities["state"] = state

        elif intent == "web_search":
            entities["query"] = extract_search_query(text, ["search for", "search the web for", "google"])

        elif intent == "knowledge_query":
            entities["query"] = extract_search_query(text, ["tell me about"])

        return entities
