"""Tests hors ligne du backend : boucle chaude (Cas 1) et assistant (Cas 2).

Open-Meteo, le LLM et le terrain (capteurs, passerelle, bus : simulateur/) sont simulés :
les tests passent sans réseau ni clé API.
Lancement : pytest -q (depuis la racine du dépôt).
"""

import importlib
import sys
from datetime import timedelta
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "simulateur"))

import simulateur as sim  # noqa: E402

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


# ---------------------------------------------------------------------
# Atelier sans materiel : le simulateur remplace capteurs, passerelle et bus
# ---------------------------------------------------------------------
def test_simulateur_remplace_le_materiel(app_module, tmp_path):
    with TestClient(app_module.app) as client:
        abris = client.get("/api/v1/abris").json()
        assert {a["id"] for a in abris} == {"ABRI-01", "ABRI-02", "ABRI-03"}
        passerelle = sim.Passerelle(client, cle="test-key", tampon=tmp_path / "tampon.jsonl")
        s = sim.Simulation(passerelle, sim.Meteo(hors_ligne=True), abris, sim.Forcages(pm25=45))

        bilan = sim.historique(s, jours=2, pas_min=60)
        assert bilan["trames"] > 100 and bilan["trajets"] > 20

        for _ in range(3):
            s.pas_bus(sim.now_utc())
        s.pas_abris(sim.now_utc())
        attente = client.get("/api/v1/abris/ABRI-01/attente").json()
        assert attente["air"]["source"] == "capteur_virtuel"
        assert attente["air"]["niveau"] == "ORANGE"
        assert attente["attente"]["eta_min"] is not None
        assert client.get("/ecran").status_code == 200


def test_passerelle_virtuelle_tamponne_pendant_une_coupure(app_module, tmp_path):
    def coupure(request):
        raise httpx.ConnectError("delestage", request=request)

    tampon = tmp_path / "tampon.jsonl"
    hors_ligne = httpx.Client(transport=httpx.MockTransport(coupure), base_url="http://x")
    trame = {
        "id": "ABRI-02",
        "pm25": 12.0,
        "t": 30.0,
        "source": "capteur_virtuel",
        "horodatage": "2026-01-15T07:40:00Z",
    }
    assert (
        sim.Passerelle(hors_ligne, "test-key", tampon).envoyer("/api/v1/telemetry", trame) is None
    )
    assert len(tampon.read_text().splitlines()) == 1

    with TestClient(app_module.app) as client:
        assert sim.Passerelle(client, "test-key", tampon).vider_tampon() == 1
        assert not tampon.exists()
        with app_module.db() as c:
            row = c.execute("SELECT horodatage, source FROM mesures_environnement").fetchone()
        assert tuple(row) == ("2026-01-15T07:40:00Z", "capteur_virtuel")


def test_capteur_virtuel_lit_open_meteo():
    def open_meteo(request):
        if "air-quality" in request.url.host:
            return httpx.Response(200, json={"current": {"pm2_5": 38.0, "pm10": 70.0}})
        cur = {
            "temperature_2m": 31.0,
            "relative_humidity_2m": 65,
            "apparent_temperature": 36.5,
            "surface_pressure": 1009.0,
            "precipitation": 3.0,
        }
        return httpx.Response(200, json={"current": cur})

    meteo = sim.Meteo(client=httpx.Client(transport=httpx.MockTransport(open_meteo)))
    abri = {"id": "ABRI-01", "latitude": 6.17, "longitude": 1.21}
    m = meteo.actuelle(abri, sim.now_utc())
    assert (m["origine"], m["pm25"], m["precip"]) == ("OPEN-METEO", 38.0, 3.0)
