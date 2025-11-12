"""REST endpoints handling configuration and analytics for LingoType."""

from __future__ import annotations

from datetime import datetime
from typing import List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from core.language_id import LANGUAGES
from core.utils import PackRegistry

router = APIRouter(tags=["rest"])


class SettingsPayload(BaseModel):
    """User-adjustable preferences forwarded by the frontend.

    Example:
        >>> SettingsPayload(aggressiveness=0.6, transliteration=True)
    """

    aggressiveness: float = Field(0.5, ge=0.0, le=1.0)
    transliteration: bool = True
    auto_download: bool = False


class MetricsResponse(BaseModel):
    """Analytics snapshot consumed by the dashboard."""

    acceptance_rate: float
    latency_ms: float
    accuracy: float
    timestamp: datetime


@router.get("/languages", response_model=List[str])
async def list_languages() -> List[str]:
    """Return supported language identifiers."""

    return LANGUAGES


@router.get("/packs")
async def list_packs() -> dict[str, dict[str, str]]:
    """Expose pack metadata from the registry cache."""

    registry = PackRegistry()
    return registry.describe_all()


@router.post("/settings")
async def update_settings(payload: SettingsPayload) -> dict[str, str]:
    """Persist incoming preference knobs.

    A real implementation would synchronize with a datastore;
    we simulate the persistence layer for now.
    """

    if payload.aggressiveness < 0 or payload.aggressiveness > 1:
        raise HTTPException(status_code=400, detail="Aggressiveness must be between 0 and 1")

    return {"status": "stored", "mode": "offline" if payload.auto_download else "manual"}


@router.get("/metrics", response_model=MetricsResponse)
async def metrics_snapshot() -> MetricsResponse:
    """Return synthetic telemetry for the analytics page."""

    return MetricsResponse(
        acceptance_rate=0.84,
        latency_ms=32.7,
        accuracy=0.91,
        timestamp=datetime.utcnow(),
    )
