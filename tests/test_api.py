"""Integration tests for MedGuide FastAPI Starter."""

from pathlib import Path
from fastapi.testclient import TestClient

from app import database
from app.main import app


def make_client(tmp_path: Path) -> TestClient:
    db_file = str(tmp_path / "test_medguide.db")
    database.DEFAULT_DB_PATH = db_file
    database.init_db(db_file)
    return TestClient(app)


def test_health(tmp_path: Path):
    with make_client(tmp_path) as client:
        res = client.get("/health")
        assert res.status_code == 200
        assert res.json()["status"] == "ok"


def test_red_flag_emergency_rule(tmp_path: Path):
    with make_client(tmp_path) as client:
        res = client.post(
            "/api/v1/triage/check",
            json={"complaint": "Şiddetli göğüs ağrısı ve nefes darlığı yaşıyorum", "duration_days": 0},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["is_emergency"] is True
        assert body["urgency"] == "acil_112"
        assert "gogus_agrisi_ve_nefes_darligi" in body["matched_rules"]


def test_musculoskeletal_routing(tmp_path: Path):
    with make_client(tmp_path) as client:
        res = client.post(
            "/api/v1/triage/check",
            json={"complaint": "Merdiven çıkarken diz ağrım oluyor", "duration_days": 10},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["is_emergency"] is False
        assert "Ortopedi" in body["suggested_department"]


def test_create_and_search_cited_document(tmp_path: Path):
    with make_client(tmp_path) as client:
        post_res = client.post(
            "/api/v1/docs",
            json={
                "title": "Diz Rehabilitasyonu Isınma Rehberi",
                "source": "Fizyoterapi Örnek Dokümanı",
                "category": "Fizik Tedavi",
                "content": "Diz egzersizleri öncesinde beş dakikalık düşük tempolu ısınma eklem stabilitesini destekler.",
            },
        )
        assert post_res.status_code == 201

        search_res = client.get("/api/v1/docs/search", params={"q": "diz ısınma eklem", "limit": 3})
        assert search_res.status_code == 200
        hits = search_res.json()["hits"]
        assert len(hits) >= 1
        assert hits[0]["title"] == "Diz Rehabilitasyonu Isınma Rehberi"
        assert hits[0]["score"] > 0


def test_invalid_payload_rejected(tmp_path: Path):
    with make_client(tmp_path) as client:
        res = client.post("/api/v1/triage/check", json={"complaint": "ab", "duration_days": -1})
        assert res.status_code == 422


def test_stroke_and_fainting_red_flags(tmp_path: Path):
    with make_client(tmp_path) as client:
        res = client.post(
            "/api/v1/triage/check",
            json={"complaint": "Ani konuşma bozukluğu ve bayılma oldu", "duration_days": 0},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["is_emergency"] is True
        assert "inme_belirtisi" in body["matched_rules"]
        assert "bilinc_kaybi" in body["matched_rules"]


def test_stats_endpoint_counts_categories(tmp_path: Path):
    with make_client(tmp_path) as client:
        res = client.get("/api/v1/stats")
        assert res.status_code == 200
        body = res.json()
        assert body["total_documents"] >= 3
        assert "Hareket" in body["categories"]
