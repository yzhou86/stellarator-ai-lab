from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import __version__
from .api import agents as agents_api
from .api import experiments as experiments_api
from .api import simulation as simulation_api

app = FastAPI(
    title="Stellarator AI Lab API",
    version=__version__,
    description="Natural-language driven stellarator simulation, agent orchestration and scientific visualization.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(simulation_api.router)
app.include_router(experiments_api.router)
app.include_router(agents_api.router)


@app.get("/")
async def root() -> dict:
    return {
        "name": "Stellarator AI Lab",
        "version": __version__,
        "docs": "/docs",
        "endpoints": [
            "/api/demo/run",
            "/api/simulations",
            "/api/simulations/{id}",
            "/api/experiments",
            "/api/field/query",
            "/api/system/status",
        ],
    }


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
