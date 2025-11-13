"""Lightweight semantic helpers: synonyms and language names in Roman script.

This is a simple, offline lookup to demonstrate the UX flow. Extend or
replace with a real synonyms/translation model as needed.
"""

from __future__ import annotations

from typing import Dict, List

LANGUAGE_NAMES: Dict[str, str] = {
    "hi": "Hindi",
    "bn": "Bengali",
    "mr": "Marathi",
    "te": "Telugu",
    "ta": "Tamil",
    "en": "English",
}


SYNONYMS_LATIN: Dict[str, Dict[str, List[str]]] = {
    # Hindi (romanized keys)
    "hi": {
        "ghar": ["house", "home", "residence"],
        "duniya": ["world", "globe", "earth"],
        "namaste": ["hello", "greetings", "hi"],
        "sahi": ["correct", "right", "proper"],
        "galat": ["wrong", "incorrect", "false"],
        "kaam": ["work", "job", "task"],
        "pyar": ["love", "affection"],
        "samay": ["time", "moment"],
    },
    # Bengali (romanized)
    "bn": {
        "bari": ["house", "home"],
        "namaskar": ["hello", "greetings"],
        "shotti": ["true", "correct"],
        "bhul": ["wrong", "mistake"],
        "dhonepata": ["coriander", "cilantro"],
    },
    # Marathi
    "mr": {
        "ghar": ["house", "home"],
        "prem": ["love", "affection"],
        "kaam": ["work", "job"],
        "kothimbir": ["coriander", "cilantro"],
    },
    # Telugu
    "te": {
        "illu": ["house", "home"],
        "prema": ["love", "affection"],
        "pani": ["work", "job"],
        "kothimeera": ["coriander", "cilantro"],
    },
    # Tamil
    "ta": {
        "veedu": ["house", "home"],
        "anbu": ["love", "affection"],
        "velai": ["work", "job"],
        "kothamalli": ["coriander", "cilantro"],
    },
    # English tokens
    "en": {
        "coriander": ["cilantro"],
        "house": ["home", "residence"],
        "hello": ["hi", "greetings"],
    },
}


def language_name(code: str) -> str:
    return LANGUAGE_NAMES.get(code, code)


def synonyms_for(token: str, language: str, limit: int = 3) -> List[str]:
    token_l = token.lower()
    items = SYNONYMS_LATIN.get(language, {}).get(token_l, [])
    return items[:limit]


# Lightweight lexical normalisations for romanized input (not true grammar).
NORMALIZE_MAPS: Dict[str, Dict[str, str]] = {
    "hi": {
        "mein": "main",
        "hu": "hoon",
        "jao": "ja",
        "jaa": "ja",
        "raha": "raha",
        "rahi": "rahi",
        "rahe": "rahe",
    },
    "mr": {
        "kothimir": "kothimbir",
        "kothmir": "kothimbir",
    },
    "te": {
        "kothimeer": "kothimeera",
    },
    "ta": {
        "kothamali": "kothamalli",
    },
    "en": {
        "cilantro": "coriander",
    },
}


def normalize_tokens(language: str, tokens: List[str]) -> List[str]:
    table = NORMALIZE_MAPS.get(language, {})
    return [table.get(tok, tok) for tok in tokens]
