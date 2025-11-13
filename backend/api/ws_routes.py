"""WebSocket endpoints delivering real-time correction suggestions."""

from __future__ import annotations

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from core.correction import CorrectionEngine
from core.semantics import language_name, synonyms_for, normalize_tokens

router = APIRouter()
engine = CorrectionEngine()


@router.websocket("/ws/correct")
async def ws_correct(websocket: WebSocket) -> None:
    """Stream ranked suggestions for every token supplied by the client."""

    await websocket.accept()
    try:
        while True:
            payload = await websocket.receive_json()
            text = payload.get("text", "")
            language = payload.get("language")  # optional source language override
            target_lang = payload.get("target_lang")  # optional transliteration target
            suggestions = engine.suggest(text=text, language=language, roman_only=True)
            lang = language or engine.lid.predict(text)
            corrected_text = engine.best_sentence(text=text, language=lang, roman_only=True)
            # active token: last token of input
            from core.utils import tokenize
            tokens = tokenize(text)
            tokens = normalize_tokens(lang, tokens)
            active = tokens[-1] if tokens else ""
            syns = synonyms_for(active, lang, limit=3) if active else []
            translit = ""
            roman_translit = ""
            if active:
                try:
                    # Roman-only mapping between languages
                    roman_translit = engine.transliterator.roman_to_roman(active, lang, (target_lang or lang))
                    # Legacy native-script rendering retained for completeness
                    translit = engine.transliterator.latin_to_indic(active, (target_lang or lang))
                except Exception:
                    roman_translit = active
                    translit = active
            english_translation = engine.transliterator.to_english(active) if active else ""
            await websocket.send_json(
                {
                    "language": lang,
                    "language_name": language_name(lang),
                    "target_language": (target_lang or lang),
                    "target_language_name": language_name(target_lang or lang),
                    "corrected_text": corrected_text,
                    "synonyms": syns,
                    "roman_transliteration": roman_translit,
                    "transliteration": translit,
                    "translation_en": english_translation,
                    "suggestions": [
                        {"token": s.token, "correction": s.correction, "confidence": s.confidence}
                        for s in suggestions
                    ],
                }
            )
    except WebSocketDisconnect:
        return
