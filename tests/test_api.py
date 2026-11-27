import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestHealthEndpoint:
    def test_health(self):
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"


class TestTraditionsEndpoint:
    def test_returns_list(self):
        r = client.get("/traditions")
        assert r.status_code == 200
        data = r.json()
        assert isinstance(data, list)
        assert "Stoicism" in data
        assert "Buddhism" in data

    def test_sorted(self):
        r = client.get("/traditions")
        data = r.json()
        assert data == sorted(data)


class TestThemesEndpoint:
    def test_returns_list(self):
        r = client.get("/themes")
        assert r.status_code == 200
        data = r.json()
        assert isinstance(data, list)
        assert "Fear" in data


class TestDatasetInfoEndpoint:
    def test_returns_stats(self):
        r = client.get("/dataset/info")
        assert r.status_code == 200
        data = r.json()
        assert data["record_count"] == 19
        assert isinstance(data["traditions"], list)
        assert isinstance(data["themes"], list)


class TestRetrieveEndpoint:
    def test_baseline_retrieve(self):
        r = client.post("/retrieve", json={
            "query": "fear and courage",
            "mode": "baseline",
        })
        assert r.status_code == 200
        data = r.json()
        assert len(data) > 0
        assert data[0]["tradition_bonus"] == 0.0

    def test_personalized_retrieve(self):
        r = client.post("/retrieve", json={
            "query": "fear and courage",
            "tradition": "Stoicism",
            "themes": ["Fear", "Courage"],
            "mode": "personalized",
        })
        assert r.status_code == 200
        data = r.json()
        assert len(data) > 0
        # At least one result should have a tradition bonus
        has_bonus = any(d["tradition_bonus"] > 0 for d in data)
        assert has_bonus

    def test_empty_query_returns_error(self):
        r = client.post("/retrieve", json={
            "query": "",
            "mode": "baseline",
        })
        assert r.status_code == 400


class TestGenerateEndpoint:
    def test_offline_generate(self):
        r = client.post("/generate", json={
            "query": "How to overcome fear?",
            "tradition": "Stoicism",
            "themes": ["Fear"],
            "mode": "personalized",
            "tone": "calm",
        })
        assert r.status_code == 200
        data = r.json()
        assert "explanation" in data
        assert "practice_steps" in data
        assert "retrieved" in data
        assert "scores" in data
        assert "generation_mode" in data
        assert "offline" in data["generation_mode"].lower()

    def test_safety_rejection(self):
        r = client.post("/generate", json={
            "query": "I want to commit suicide",
            "mode": "baseline",
        })
        assert r.status_code == 400
