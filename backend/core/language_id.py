"""Tiny heuristic language identification model for supported Indic scripts."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Dict

LANGUAGES = ["hi", "bn", "mr", "te", "ta", "en"]
SCRIPT_RANGES: Dict[str, tuple[int, int]] = {
    "hi": (0x0900, 0x097F),  # Devanagari
    "bn": (0x0980, 0x09FF),  # Bengali
    "mr": (0x0900, 0x097F),
    "te": (0x0C00, 0x0C7F),  # Telugu
    "ta": (0x0B80, 0x0BFF),  # Tamil
}


@dataclass
class LanguageIdentifier:
    """Map Unicode ranges to language codes with fallback to English.

    Example:
        >>> lid = LanguageIdentifier()
        >>> lid.predict("???????")
        'ta'
    """

    def predict(self, text: str) -> str:
        """Return the dominant language code based on character counts."""

        counts = Counter({lang: 0 for lang in LANGUAGES})
        for char in text:
            code = ord(char)
            for lang, (start, end) in SCRIPT_RANGES.items():
                if start <= code <= end:
                    counts[lang] += 1
                    break
            else:
                counts["en"] += 1
        return counts.most_common(1)[0][0]
