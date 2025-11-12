"""Ranking heuristics merging LM probabilities with edit distance."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Tuple


@dataclass
class Ranker:
    """Combine symbol distance and neural LM scores into a single metric.

    Example:
        >>> ranker = Ranker()
        >>> ranker.score(edit_distance_score=0.8, lm_confidence=0.9)
        0.8600000000000001
    """

    lm_weight: float = 0.65

    def score(self, edit_distance_score: float, lm_confidence: float) -> float:
        """Compute blended score bounded between 0 and 1."""

        edit_component = (1 - self.lm_weight) * edit_distance_score
        lm_component = self.lm_weight * lm_confidence
        return min(1.0, edit_component + lm_component)

    def rerank(self, candidates: Iterable[Tuple[str, float, float]]) -> List[Tuple[str, float]]:
        """Return sorted candidates using the blended metric."""

        scored = [
            (word, self.score(edit_score, lm_score))
            for word, edit_score, lm_score in candidates
        ]
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored
