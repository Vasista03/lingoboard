"""Unit tests covering the correction engine."""

from core.correction import CorrectionEngine


def test_suggest_returns_predictions() -> None:
    """Ensure suggest produces at least one candidate."""

    engine = CorrectionEngine()
    suggestions = engine.suggest("namaste duniya")
    assert suggestions, "Expected non-empty suggestions"
    assert suggestions[0].correction
