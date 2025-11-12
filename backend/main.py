"""Main FastAPI application entry for the LingoType backend.

This module wires together the REST and WebSocket routers and exposes
utility commands for development-time local execution.

Example:
    $ uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api import rest_routes, ws_routes, pack_routes


app = FastAPI(title="LingoType Backend", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(rest_routes.router, prefix="/api")
app.include_router(pack_routes.router, prefix="/api")
app.include_router(ws_routes.router)


@app.get("/health", tags=["system"])
async def health_check() -> dict[str, str]:
    """Return a lightweight probe for uptime monitoring."""

    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
