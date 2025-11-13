"""Transliteration utilities for Roman-only and Indic script outputs.

Provides two layers:
- roman_to_roman: map between languages but keep Latin characters
- latin_to_indic: legacy function that renders to native script when known
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

TRANSLIT_TABLE: Dict[str, Dict[str, str]] = {
    "hi": {"namaste": "नमस्ते", "duniya": "दुनिया", "ghar": "घर"},
    "bn": {"namaskar": "নমস্কার", "bari": "বাড়ি"},
    "ta": {"vanakkam": "வணக்கம்", "veedu": "வീട്"},
    "te": {"namaskaram": "నమస్కారం", "illu": "ఇల్లు"},
    "mr": {"shakti": "शक्ति", "ghar": "घर"},
}

# Concept dictionary to enable Roman-to-Roman transliteration across languages.
# Keys are English lemmas; values are per-language romanized equivalents.
CONCEPTS: Dict[str, Dict[str, str]] = {
    "hello": {"en": "hello", "hi": "namaste", "bn": "namaskar", "ta": "vanakkam", "te": "namaskaram", "mr": "namaskar"},
    "house": {"en": "house", "hi": "ghar", "bn": "bari", "ta": "veedu", "te": "illu", "mr": "ghar"},
    "world": {"en": "world", "hi": "duniya", "bn": "duniya"},
    "love": {"en": "love", "hi": "pyar", "mr": "prem", "te": "prema", "ta": "anbu"},
    "work": {"en": "work", "hi": "kaam", "mr": "kaam", "te": "pani", "ta": "velai"},
    "time": {"en": "time", "hi": "samay"},
    # Coriander family: map across languages in roman script
    "coriander": {
        "en": "coriander",
        "hi": "dhaniya",
        "bn": "dhonepata",
        "mr": "kothimbir",
        "te": "kothimeera",
        "ta": "kothamalli",
    },
}

def _find_concept_by_token(token: str) -> Optional[str]:
    t = token.lower()
    for concept, mapping in CONCEPTS.items():
        if t in mapping.values():
            return concept
    return None


@dataclass
class Transliterator:
    """Perform deterministic transliteration using lookup tables.

    Example:
        >>> Transliterator().latin_to_indic("vanakkam", "ta")
        'வணக்கம்'
    """

    def latin_to_indic(self, token: str, target_lang: str) -> str:
        """Return transliterated string when known, else original."""

        table = TRANSLIT_TABLE.get(target_lang, {})
        return table.get(token.lower(), token)

    def roman_to_roman(self, token: str, source_lang: str | None, target_lang: str) -> str:
        """Map a romanized token between languages while staying in Latin script.

        If the token maps to a shared concept (e.g., house/ghar/veedu), return the
        target language equivalent; otherwise return the original token.
        """

        # If source is English and target is English, nothing to do
        if (source_lang or "en") == target_lang:
            return token

        concept = _find_concept_by_token(token)
        if concept is None:
            # Fallback: if English word present as concept key
            if token.lower() in CONCEPTS:
                concept = token.lower()
            else:
                return token

        target = CONCEPTS.get(concept, {}).get(target_lang)
        return target or token

    def to_english(self, token: str) -> str:
        """Return the English lemma for a token when found, else the token."""
        concept = _find_concept_by_token(token)
        if concept is None:
            return token
        return CONCEPTS.get(concept, {}).get("en", token)
