"""WebSocket endpoints delivering real-time correction suggestions."""

from __future__ import annotations

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from core.correction import CorrectionEngine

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
            language = payload.get("language")
            suggestions = engine.suggest(text=text, language=language)
            await websocket.send_json(
                {
                    "language": language or engine.lid.predict(text),
                    "suggestions": [
                        {"token": s.token, "correction": s.correction, "confidence": s.confidence}
                        for s in suggestions
                    ],
                }
            )
    except WebSocketDisconnect:
        return
