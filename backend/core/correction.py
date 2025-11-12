"""Correction and suggestion engine orchestrating SymSpell and ranking."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

try:  # SymSpell is optional during unit tests.
    from symspellpy import SymSpell, Verbosity
except ImportError:  # pragma: no cover
    SymSpell = None  # type: ignore
    Verbosity = None  # type: ignore

from .language_id import LanguageIdentifier
from .ranking import Ranker
from .transliteration import Transliterator
from .utils import tokenize


@dataclass
class Suggestion:
    """Container returned to clients for each candidate word."""

    token: str
    correction: str
    confidence: float


class CorrectionEngine:
    """Provide spell correction for multilingual, code-mixed input.

    Example:
        >>> engine = CorrectionEngine()
        >>> engine.suggest("namaste duniyaa")
        [Suggestion(token='namaste', correction='namaste', confidence=0.9), ...]
    """

    def __init__(
        self,
        dictionary_path: Path | None = None,
        max_dictionary_edit_distance: int = 2,
    ) -> None:
        self.lid = LanguageIdentifier()
        self.rank = Ranker()
        self.transliterator = Transliterator()
        self.symspell = self._init_symspell(dictionary_path, max_dictionary_edit_distance)
        self._fallback_dictionary: Dict[str, List[str]] = {
            "hi": ["namaste", "duniya"],
            "en": ["world", "keyboard"],
            "ta": ["vanakkam", "tamil"],
        }

    def _init_symspell(self, dictionary_path: Path | None, max_distance: int) -> SymSpell | None:
        if SymSpell is None:
            return None
        symspell = SymSpell(max_dictionary_edit_distance=max_distance, prefix_length=7)
        dictionary_path = dictionary_path or Path(__file__).with_name("sample_dictionary.txt")
        if dictionary_path.exists():
            symspell.load_dictionary(str(dictionary_path), term_index=0, count_index=1)
        else:
            symspell.create_dictionary_entry("namaste", 10)
            symspell.create_dictionary_entry("duniya", 5)
        return symspell

    def _lm_confidence(self, token: str, candidate: str) -> float:
        overlap = len(set(token) & set(candidate)) / max(len(candidate), 1)
        return min(1.0, 0.5 + overlap / 2)

    def _symspell_candidates(self, token: str) -> List[tuple[str, float, float]]:
        if self.symspell is None:
            return [
                (word, 0.5, 0.8)
                for word in self._fallback_dictionary.get("en", [])
                if word.startswith(token[0])
            ] or [(token, 0.4, 0.4)]
        suggestions = self.symspell.lookup(token, Verbosity.TOP, max_edit_distance=2, transfer_casing=True)
        return [
            (suggestion.term, 1.0 - suggestion.distance / 2, self._lm_confidence(token, suggestion.term))
            for suggestion in suggestions
        ]

    def suggest(self, text: str, language: str | None = None, top_k: int = 3) -> List[Suggestion]:
        """Return ranked suggestions for each token in the sequence."""

        predictions: List[Suggestion] = []
        lang = language or self.lid.predict(text)
        for token in tokenize(text):
            candidates = self._symspell_candidates(token)
            reranked = self.rank.rerank(candidates)
            for correction, confidence in reranked[:top_k]:
                transliterated = self.transliterator.latin_to_indic(correction, lang)
                predictions.append(Suggestion(token=token, correction=transliterated, confidence=confidence))
        return predictions
