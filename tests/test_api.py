from fastapi.testclient import TestClient
from src.api.main import app

VALID = {
    "shape_area": 500,
    "shape_leng": 1000,
    "year": 2015,
    "family_freq": 0.01,
    "citation_len": 50,
    "citation_words": 5,
}


def test_health(api_env):
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["model_loaded"] is True


def test_group_stats(api_env):
    with TestClient(app) as client:
        response = client.get("/groups/MYCTOPHIDAE/stats")
    assert response.status_code == 200
    assert "median" in response.json()


def test_top_limit(api_env):
    with TestClient(app) as client:
        response = client.get("/features/top?limit=5")
    assert response.status_code == 200
    assert len(response.json()) == 5


def test_predict_ok(api_env):
    with TestClient(app) as client:
        response = client.post("/predict", json=VALID)
    assert response.status_code == 200
    assert "prediction" in response.json()


def test_predict_invalid(api_env):
    bad = {**VALID, "shape_area": -5}
    with TestClient(app) as client:
        response = client.post("/predict", json=bad)
    assert response.status_code == 422
