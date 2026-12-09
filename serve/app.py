"""RUL prediction service: sensor history of one engine in -> RUL + calibrated interval out.

    uv run uvicorn serve.app:app --port 8000          # local, docs at http://localhost:8000/docs
    docker compose up --build                          # same service in Docker (see compose.yaml)
    curl -X POST localhost:8000/predict -H "Content-Type: application/json" -d @serve/example_request.json

Environment variables:
    RUL_ARTIFACT       model bundle to serve, relative to the repo root or absolute
                       (default: artifacts/tcn_ensemble/FD001; FD002-FD004 are also shipped)
    RUL_INTERVAL       default confidence level of the interval in percent: 90 (default), 95 or 99;
                       a request can still ask for another of these with "level"
    TORCH_NUM_THREADS  CPU threads for inference (default: PyTorch's choice)
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

import pandas as pd
import torch
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel, Field

from src.artifact import Bundle
from src.data import SENSORS_ALL, SETTINGS

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / os.environ.get("RUL_ARTIFACT", "artifacts/tcn_ensemble/FD001")
COLUMNS = SETTINGS + SENSORS_ALL
LEVELS = (0.9, 0.95, 0.99)  # selectable confidence levels of the interval


def parse_level(value) -> float:
    """0.95 or 95 -> 0.95; anything else than 90 / 95 / 99 % raises ValueError."""
    level = float(value)
    level = level / 100 if level > 1 else level
    for allowed in LEVELS:
        if abs(level - allowed) < 1e-9:
            return allowed
    raise ValueError(f"confidence level must be 90, 95 or 99 % (0.9, 0.95, 0.99), got {value!r}")


DEFAULT_LEVEL = parse_level(os.environ.get("RUL_INTERVAL", "90"))  # a bad value stops the service at startup

state: dict = {"bundle": None, "error": None}


def load_bundle() -> None:
    try:
        state["bundle"], state["error"] = Bundle(ARTIFACT), None
    except Exception as exc:  # the service stays up and reports the problem on /health
        state["bundle"], state["error"] = None, f"cannot load model artifact at {ARTIFACT}: {exc!r}"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    if os.environ.get("TORCH_NUM_THREADS"):
        torch.set_num_threads(int(os.environ["TORCH_NUM_THREADS"]))
    load_bundle()  # load once at startup, not on the first request
    yield


app = FastAPI(title="C-MAPSS RUL prediction", version="0.2.0", lifespan=lifespan,
              description="Remaining useful life of a turbofan engine with a calibrated prediction interval "
                          "(deep ensemble of TCNs + normalised split conformal).")


class PredictRequest(BaseModel):
    rows: list[list[float]] = Field(..., min_length=1, description=(
        "Sensor history of ONE engine, oldest cycle first. Each row: 3 operating settings + 21 sensors "
        "(column order of the C-MAPSS files without unit and cycle). Use >= 30 rows for best results; "
        "shorter histories are front-padded like in training."))
    level: float | None = Field(None, description=(
        "Confidence level of the interval: 0.9, 0.95 or 0.99 (90, 95, 99 are accepted too). "
        "Default: the service's RUL_INTERVAL (90 % unless configured)."))


class PredictResponse(BaseModel):
    rul: float = Field(description="Predicted remaining useful life in cycles (target capped at 125 in training)")
    lower: float = Field(description="Lower interval bound (clipped at 0)")
    upper: float
    level: float
    sigma: float = Field(description="Predictive standard deviation of the ensemble (aleatoric + epistemic)")
    method: str


def bundle_or_503() -> Bundle:
    if state["bundle"] is None:
        raise HTTPException(503, state["error"] or "model not loaded")
    return state["bundle"]


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse("/docs")


@app.get("/health")
def health():
    """200 when the model is loaded (used by the Docker healthcheck), 503 otherwise."""
    bundle = state["bundle"]
    if bundle is None:
        return JSONResponse({"status": "error", "artifact": str(ARTIFACT), "detail": state["error"]}, 503)
    return {"status": "ok", "artifact": str(ARTIFACT), "subset": bundle.meta["subset"],
            "levels": available_levels(bundle), "default_level": DEFAULT_LEVEL, "window": bundle.window,
            "members": len(bundle.members)}


def available_levels(bundle: Bundle) -> list[float]:
    return [lv for lv in LEVELS if lv in bundle.conformal_q]


@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest) -> dict:
    bundle = bundle_or_503()
    if any(len(row) != len(COLUMNS) for row in req.rows):
        raise HTTPException(422, f"every row needs {len(COLUMNS)} values: {', '.join(COLUMNS)}")
    try:
        level = DEFAULT_LEVEL if req.level is None else parse_level(req.level)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
    if level not in bundle.conformal_q:  # e.g. an older bundle without the 99 % calibration
        raise HTTPException(422, f"this model is calibrated for {available_levels(bundle)} only")
    return bundle.predict(pd.DataFrame(req.rows, columns=COLUMNS), level)
