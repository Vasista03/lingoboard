"""Language-pack lifecycle endpoints for LingoType."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from core.utils import PackRegistry

router = APIRouter(tags=["packs"])
registry = PackRegistry()


@router.post("/packs/{language}/download")
async def download_pack(language: str) -> dict[str, str]:
    """Simulate a pack download while validating availability."""

    if not registry.has(language):
        raise HTTPException(status_code=404, detail="Unknown language pack")
    registry.mark_installed(language)
    return {"status": "downloaded", "language": language}


@router.post("/packs/{language}/update")
async def update_pack(language: str) -> dict[str, str]:
    """Trigger an update for an installed pack."""

    if not registry.is_installed(language):
        raise HTTPException(status_code=400, detail="Pack must be installed first")
    registry.bump_version(language)
    return {"status": "updated", "language": language, "version": registry.version(language)}


@router.delete("/packs/{language}")
async def remove_pack(language: str) -> dict[str, str]:
    """Remove a cached pack when storage is scarce."""

    if not registry.is_installed(language):
        raise HTTPException(status_code=404, detail="Pack not installed")
    registry.remove(language)
    return {"status": "removed", "language": language}
