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
    assert body["status"] == "ok" and body["members"] == 5
    assert body["levels"] == [0.9, 0.95, 0.99] and body["default_level"] == 0.9


def test_predict_example(client):
    req = json.loads((ROOT / "serve" / "example_request.json").read_text())
    r = client.post("/predict", json=req)
    assert r.status_code == 200
    out = r.json()
    assert 0 <= out["lower"] <= out["rul"] <= out["upper"] and out["sigma"] > 0
    assert out["lower"] <= 112 <= out["upper"]  # true RUL of FD001 test engine 1


def test_short_history_is_padded(client):
    req = json.loads((ROOT / "serve" / "example_request.json").read_text())
    r = client.post("/predict", json={"rows": req["rows"][:5], "level": 0.99})
    assert r.status_code == 200


def test_interval_levels_nest(client):
    rows = json.loads((ROOT / "serve" / "example_request.json").read_text())["rows"]
    out = {lv: client.post("/predict", json={"rows": rows, "level": lv}).json() for lv in (0.9, 0.95, 0.99)}
    assert all(o["level"] == lv for lv, o in out.items())
    assert out[0.9]["upper"] < out[0.95]["upper"] < out[0.99]["upper"]  # higher confidence -> wider interval
    assert out[0.9]["lower"] >= out[0.95]["lower"] >= out[0.99]["lower"]
    assert client.post("/predict", json={"rows": rows}).json()["level"] == 0.9  # default
    assert client.post("/predict", json={"rows": rows, "level": 95}).json() == out[0.95]  # percent accepted


def test_default_level_is_configurable(client, monkeypatch):
    rows = json.loads((ROOT / "serve" / "example_request.json").read_text())["rows"]
    monkeypatch.setattr(service, "DEFAULT_LEVEL", service.parse_level("99"))
    assert client.post("/predict", json={"rows": rows}).json()["level"] == 0.99


@pytest.mark.parametrize("value", ["80", "0.5", "100", "abc"])
def test_invalid_default_level_is_rejected(value):
    with pytest.raises(ValueError):
        service.parse_level(value)


@pytest.mark.parametrize("payload", [
    {"rows": [[0.0] * 23], "level": 0.9},   # wrong number of columns
    {"rows": [[0.0] * 24], "level": 0.7},   # level not offered
    {"rows": [[0.0] * 24], "level": 0.5},   # no longer offered: only 90 / 95 / 99 %
    {"rows": [[0.0] * 24], "level": 99.5},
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
