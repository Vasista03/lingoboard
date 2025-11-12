"""Latin to Indic transliteration utilities backed by heuristic rules."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

TRANSLIT_TABLE: Dict[str, Dict[str, str]] = {
    "hi": {"namaste": "नमस्ते", "duniya": "दुनिया"},
    "bn": {"namaskar": "নমস্কার"},
    "ta": {"vanakkam": "வணக்கம்"},
    "te": {"namaskaram": "నమస్కారం"},
    "mr": {"shakti": "शक्ति"},
}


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
