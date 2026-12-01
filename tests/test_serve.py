"""API tests against the shipped model bundle (artifacts/tcn_ensemble/FD001)."""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from serve import app as service

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(not (service.ARTIFACT / "meta.json").exists(), reason="no model artifact")


@pytest.fixture(scope="module")
def client():
    with TestClient(service.app) as c:  # the context manager runs the startup (model loading)
        yield c


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok" and body["members"] == 5 and 0.9 in body["levels"]


def test_predict_example(client):
    req = json.loads((ROOT / "serve" / "example_request.json").read_text())
    r = client.post("/predict", json=req)
    assert r.status_code == 200
    out = r.json()
    assert 0 <= out["lower"] <= out["rul"] <= out["upper"] and out["sigma"] > 0
    assert out["lower"] <= 112 <= out["upper"]  # true RUL of FD001 test engine 1


def test_short_history_is_padded(client):
    req = json.loads((ROOT / "serve" / "example_request.json").read_text())
    r = client.post("/predict", json={"rows": req["rows"][:5], "level": 0.5})
    assert r.status_code == 200


@pytest.mark.parametrize("payload", [
    {"rows": [[0.0] * 23], "level": 0.9},   # wrong number of columns
    {"rows": [[0.0] * 24], "level": 0.7},   # level not calibrated
    {"rows": [], "level": 0.9},              # empty history
])
def test_invalid_requests(client, payload):
    assert client.post("/predict", json=payload).status_code == 422


def test_missing_artifact_reports_503(monkeypatch):
    monkeypatch.setattr(service, "ARTIFACT", ROOT / "does_not_exist")
    with TestClient(service.app) as c:
        assert c.get("/health").status_code == 503
        assert c.post("/predict", json={"rows": [[0.0] * 24]}).status_code == 503
    monkeypatch.undo()
    service.load_bundle()  # restore the real model for any later test
