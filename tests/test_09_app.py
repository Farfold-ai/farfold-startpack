"""STEP 9 · 화면 연결 — mylab/api.py (FastAPI) + web/"""
import pytest

from conftest import load


@pytest.fixture
def client():
    from fastapi.testclient import TestClient
    return TestClient(load("api").app)


def test_page_and_meta(client):
    assert client.get("/").status_code == 200
    assert {"sma", "cross", "momentum"} <= set(client.get("/api/meta").json()["rules"])  # 내가 더한 전략이 있어도 통과


def test_bad_inputs_get_400_with_a_message(client):
    base = {"ticker": "AAPL", "rule": "sma", "params": {"n": 50}, "cost": 0.001}
    for patch in ({"ticker": "삼성전자"}, {"rule": "short"}, {"params": {"n": 999}}):
        r = client.post("/api/run", json={**base, **patch})
        assert r.status_code == 400 and r.json()["detail"], patch
