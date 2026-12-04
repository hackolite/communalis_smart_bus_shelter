"""Tests hors ligne du backend : boucle chaude (Cas 1) et assistant (Cas 2).

Open-Meteo et le LLM sont simulés : les tests passent sans réseau ni clé API.
Lancement : pytest -q (depuis la racine du dépôt).
"""

import importlib
import sys
from datetime import timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

HEADERS = {"X-API-Key": "test-key"}


@pytest.fixture()
def app_module(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("API_KEY", "test-key")
    monkeypatch.setenv("EVENTS_API_URL", "")
    main = importlib.reload(importlib.import_module("main"))

    async def meteo_simulee():
        now = main.now_utc()
        main.STATE["meteo"] = {
            "temperature_c": 31.0,
            "humidite_pct": 70,
            "temp_ressentie_c": 36.0,
            "precipitation_mm": 0.0,
            "proba_pluie_3h_pct": 80,
            "pluie_prevue_3h_mm": 4.2,
            "pm25_modele": 30.0,
            "pm10_modele": 60.0,
            "poussiere_modele": 40.0,
        }
        main.STATE["hourly"] = [
            {
                "time": now + timedelta(hours=h),
                "proba": 80,
                "precip": 1.0,
                "ressentie": 36.0,
            }
            for h in range(6)
        ]
        return main.STATE["meteo"]

    async def llm_simule(faits, question):
        return "Réponse simulée"

    monkeypatch.setattr(main, "ingest_open_meteo", meteo_simulee)
    monkeypatch.setattr(main, "forge_reponse", llm_simule)
    return main


def test_fonctions_pures(app_module):
    m = app_module
    assert m.haversine_m(6.1319, 1.2228, 6.1319, 1.2228) == pytest.approx(0)
    assert 1000 < m.haversine_m(6.1635, 1.2135, 6.1725, 1.2135) < 1010
    assert m.air_level(42.5)[0] == "ORANGE"
    assert m.classe_pluie(0.0) == "sec"
    assert m.classe_pluie(8.0) == "forte"


def test_boucle_chaude_cas1(app_module):
    with TestClient(app_module.app) as client:
        trame = {
            "id": "ABRI-01",
            "seq": 1,
            "pm25": 42.5,
            "pm10": 80.1,
            "pm_ok": True,
            "t": 33.4,
            "h": 62,
            "p": 1009.8,
            "at": 38.1,
            "led": "ORANGE",
        }
        r = client.post("/api/v1/telemetry", json=trame, headers=HEADERS)
        assert r.status_code == 200 and r.json()["downlink"]["id"] == "ABRI-01"

        assert client.post("/api/v1/telemetry", json=trame).status_code == 401

        bus = {
            "bus_id": "BUS-12",
            "ligne": "L1",
            "latitude": 6.1635,
            "longitude": 1.2135,
            "vitesse_kmh": 15,
            "cap_deg": 0,
        }
        assert client.post("/api/v1/bus/position", json=bus, headers=HEADERS).status_code == 200

        attente = client.get("/api/v1/abris/ABRI-01/attente").json()
        assert attente["air"]["niveau"] == "ORANGE"
        assert 4 < attente["attente"]["eta_min"] < 7


def test_assistant_cas2_le_code_calcule(app_module):
    with TestClient(app_module.app) as client:
        r = client.post(
            "/api/v1/assistant",
            json={"latitude": 6.1319, "longitude": 1.2228, "profil": "senior"},
        )
        assert r.status_code == 200
        corps = r.json()
        assert corps["reponse"] == "Réponse simulée"
        assert any("Pluie" in a for a in corps["faits"]["alertes"])
        assert corps["faits"]["abri_le_plus_proche"]["nom"]
