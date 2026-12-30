"""FastAPI entrypoint.

Dev: ``uv run uvicorn sdc.api.main:app --reload``  or  ``uv run sdc-api``.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sdc import __version__
from sdc.api.routes import agent, breaks, health, sop
from sdc.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    app = FastAPI(title="Settlement Desk Copilot API", version=__version__)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    for r in (health.router, breaks.router, agent.router, sop.router):
        app.include_router(r, prefix="/api")
    return app


app = create_app()


def run() -> None:
    import uvicorn

    uvicorn.run("sdc.api.main:app", host="0.0.0.0", port=8000, reload=True)  # noqa: S104
