"""
main.py - Backend Abri Bus Intelligent (Cas 1 + Cas 2 + LLM)
Principe : le code CALCULE (ETA, heure de depart, tri), le LLM VERBALISE.
"""

import asyncio
import json
import math
import os
import secrets
import sqlite3
import statistics
from contextlib import asynccontextmanager, contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal, Optional

import httpx
from anthropic import AsyncAnthropic
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

# =====================================================================
# 1. CONFIGURATION
# =====================================================================
DB_PATH = os.getenv("DB_PATH", "lome.db")
API_KEY = os.getenv("API_KEY", "CHANGEZ-MOI")
EVENTS_API_URL = os.getenv("EVENTS_API_URL", "")
LLM_MODEL = os.getenv("LLM_MODEL", "claude-sonnet-5-5")

LOME_LAT, LOME_LON = 6.1319, 1.2228
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_AQ_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
INGEST_EVERY_S = 600  # Open-Meteo + evenements : toutes les 10 min

ROAD_FACTOR = 1.3  # distance routiere ~ 1,3 x distance a vol d'oiseau
DEFAULT_SPEED_KMH = 18.0  # vitesse bus urbain par defaut
MIN_SPEED_KMH = 6.0  # plancher (bus a l'arret, embouteillage)
WALK_KMH = 4.5
MIN_SAMPLES_COEFF = 20  # nb de trajets mini pour faire confiance a l'historique
DEFAULT_COEFF = {"sec": 1.0, "faible": 1.1, "moderee": 1.25, "forte": 1.5}

# Seuils PM2.5 (identiques au firmware) : (limite haute, couleur, message)
LEVELS = [
    (15, "VERT", "Air bon."),
    (35, "JAUNE", "Air modere : personnes sensibles, limitez l'effort."),
    (
        55,
        "ORANGE",
        "Air mauvais pour les personnes sensibles : evitez l'attente prolongee.",
    ),
    (
        150,
        "ROUGE",
        "Air mauvais pour tous : masque conseille, preferez un lieu couvert.",
    ),
    (float("inf"), "VIOLET", "Air tres mauvais : evitez de rester a l'exterieur."),
]

# Etat en memoire (rafraichi par la boucle d'ingestion)
STATE = {"meteo": None, "hourly": [], "rain_alert": False}


# =====================================================================
# 2. OUTILS : temps, base de donnees, geometrie
# =====================================================================
def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s: str) -> datetime:
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)  # Lome = UTC+0


@contextmanager
def db():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    schema = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
    with db() as c:
        c.executescript(schema)


def haversine_m(lat1, lon1, lat2, lon2) -> float:
    r = 6371008.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def bearing_deg(lat1, lon1, lat2, lon2) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


def angle_diff(a: float, b: float) -> float:
    d = abs(a - b) % 360
    return min(d, 360 - d)


def air_level(pm25: float):
    for limit, name, msg in LEVELS:
        if pm25 <= limit:
            return name, msg


def classe_pluie(mm_h: float) -> str:
    if mm_h < 0.1:
        return "sec"
    if mm_h < 2.5:
        return "faible"
    if mm_h < 7.6:
        return "moderee"
    return "forte"


# =====================================================================
# 3. OPEN-METEO (reel) + ingestion dans la base froide
# =====================================================================
async def fetch_open_meteo(client: httpx.AsyncClient) -> dict:
    params = {
        "latitude": LOME_LAT,
        "longitude": LOME_LON,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
        "hourly": "precipitation_probability,precipitation,apparent_temperature,uv_index",
        "forecast_days": 1,
        "timezone": "GMT",
    }
    r = await client.get(OPEN_METEO_URL, params=params, timeout=15)
    r.raise_for_status()
    return r.json()


async def fetch_air(client: httpx.AsyncClient) -> dict:
    params = {
        "latitude": LOME_LAT,
        "longitude": LOME_LON,
        "current": "pm10,pm2_5,dust,us_aqi,uv_index",
        "timezone": "GMT",
    }
    r = await client.get(OPEN_METEO_AQ_URL, params=params, timeout=15)
    r.raise_for_status()
    return r.json()


def summarize_meteo(meteo: dict, air: dict):
    cur, hr = meteo["current"], meteo["hourly"]
    hourly = [
        {"time": parse_iso(t), "proba": p or 0, "precip": m or 0.0, "ressentie": a}
        for t, p, m, a in zip(
            hr["time"],
            hr["precipitation_probability"],
            hr["precipitation"],
            hr["apparent_temperature"],
        )
    ]
    now = now_utc()
    prochaines = [
        h for h in hourly if now - timedelta(hours=1) <= h["time"] <= now + timedelta(hours=3)
    ]
    acur = air.get("current", {})
    summary = {
        "temperature_c": cur["temperature_2m"],
        "humidite_pct": cur["relative_humidity_2m"],
        "temp_ressentie_c": cur["apparent_temperature"],
        "precipitation_mm": cur["precipitation"] or 0.0,
        "proba_pluie_3h_pct": max([h["proba"] for h in prochaines], default=0),
        "pluie_prevue_3h_mm": round(sum(h["precip"] for h in prochaines), 1),
        "pm25_modele": acur.get("pm2_5"),
        "pm10_modele": acur.get("pm10"),
        "poussiere_modele": acur.get("dust"),
    }
    return summary, hourly


async def ingest_open_meteo() -> dict:
    async with httpx.AsyncClient() as client:
        meteo, air = await asyncio.gather(fetch_open_meteo(client), fetch_air(client))
    summary, hourly = summarize_meteo(meteo, air)
    STATE["meteo"], STATE["hourly"] = summary, hourly
    STATE["rain_alert"] = summary["precipitation_mm"] >= 0.1 or summary["proba_pluie_3h_pct"] >= 60
    with db() as c:
        c.execute(
            """INSERT INTO mesures_environnement
               (abri_id, horodatage, source, pm25, pm10, temperature_c, humidite_pct,
                temp_ressentie_c, precipitation_mm, proba_pluie_pct)
               VALUES (NULL, ?, 'open-meteo', ?, ?, ?, ?, ?, ?, ?)""",
            (
                iso(now_utc()),
                summary["pm25_modele"],
                summary["pm10_modele"],
                summary["temperature_c"],
                summary["humidite_pct"],
                summary["temp_ressentie_c"],
                summary["precipitation_mm"],
                summary["proba_pluie_3h_pct"],
            ),
        )
    return summary


def meteo_at(dt: datetime) -> Optional[dict]:
    if not STATE["hourly"]:
        return None
    return min(STATE["hourly"], key=lambda h: abs((h["time"] - dt).total_seconds()))


# =====================================================================
# 4. EVENEMENTS (contrat JSON de la section 2.3)
# =====================================================================
async def refresh_events() -> int:
    if not EVENTS_API_URL:
        return 0
    async with httpx.AsyncClient(follow_redirects=True) as client:
        r = await client.get(EVENTS_API_URL, timeout=20)
        r.raise_for_status()
        data = r.json()
    items = data.get("events", []) if isinstance(data, dict) else data
    maj, n = iso(now_utc()), 0
    with db() as c:
        for e in items:
            try:
                titre = e["titre"]
                debut = parse_iso(e["debut"])
                fin = parse_iso(e["fin"]) if e.get("fin") else debut + timedelta(hours=2)
            except (KeyError, ValueError, TypeError):
                continue  # ligne invalide : on l'ignore
            eid = str(e.get("id") or (titre + "-" + iso(debut)))
            c.execute(
                """INSERT INTO evenements (id, titre, lieu, latitude, longitude, debut, fin,
                                           categorie, couvert, prix, url, maj)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(id) DO UPDATE SET titre=excluded.titre, lieu=excluded.lieu,
                     latitude=excluded.latitude, longitude=excluded.longitude,
                     debut=excluded.debut, fin=excluded.fin, categorie=excluded.categorie,
                     couvert=excluded.couvert, prix=excluded.prix, url=excluded.url, maj=excluded.maj""",
                (
                    eid,
                    titre,
                    e.get("lieu"),
                    e.get("lat"),
                    e.get("lon"),
                    iso(debut),
                    iso(fin),
                    e.get("categorie"),
                    1 if e.get("couvert") else 0,
                    e.get("prix"),
                    e.get("url"),
                    maj,
                ),
            )
            n += 1
    return n


async def ingest_loop():
    while True:
        try:
            await ingest_open_meteo()
        except Exception as ex:
            print("[ingest] Open-Meteo :", repr(ex))
        try:
            await refresh_events()
        except Exception as ex:
            print("[ingest] evenements :", repr(ex))
        await asyncio.sleep(INGEST_EVERY_S)


# =====================================================================
# 5. APPLICATION FASTAPI, SECURITE, MODELES
# =====================================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    task = asyncio.create_task(ingest_loop())
    yield
    task.cancel()


app = FastAPI(title="Abri Bus Intelligent - Lome", version="1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


def check_key(x_api_key: str = Header(default="")):
    if not secrets.compare_digest(x_api_key, API_KEY):
        raise HTTPException(status_code=401, detail="Cle API invalide")


class Telemetry(BaseModel):
    id: str
    seq: Optional[int] = None
    pm25: Optional[float] = None
    pm10: Optional[float] = None
    pm_ok: bool = True
    t: Optional[float] = None
    h: Optional[float] = None
    p: Optional[float] = None
    at: Optional[float] = None
    led: Optional[str] = None
    rssi: Optional[int] = None
    snr: Optional[float] = None
    # Atelier sans materiel : le simulateur s'annonce 'capteur_virtuel' (honnetete des donnees)
    source: Literal["capteur_local", "capteur_virtuel"] = "capteur_local"
    # Heure de la mesure (trame tamponnee puis renvoyee) ; sinon heure de reception
    horodatage: Optional[str] = None


class BusPosition(BaseModel):
    bus_id: str
    ligne: Optional[str] = None
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    vitesse_kmh: Optional[float] = None
    cap_deg: Optional[float] = None
    precision_m: Optional[float] = None
    horodatage: Optional[str] = None


class Trajet(BaseModel):
    bus_id: str
    ligne: Optional[str] = None
    abri_depart_id: str
    abri_arrivee_id: str
    ts_depart: str
    ts_arrivee: str
    distance_m: float = Field(gt=0)
    precip_mm_h: float = 0.0


class AssistantRequest(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    question: Optional[str] = None
    profil: Optional[str] = None  # ex. 'femme enceinte', 'asthmatique', 'senior'


# =====================================================================
# 6. CAS 1 - TELEMETRIE ABRI, GPS CHAUFFEUR, ETA PONDERE PAR LA PLUIE
# =====================================================================
@app.get("/api/v1/health")
async def health():
    return {
        "ok": True,
        "meteo_chargee": STATE["meteo"] is not None,
        "heure_utc": iso(now_utc()),
    }


@app.get("/driver")
async def driver_page():
    return FileResponse(Path(__file__).parent / "driver.html")


@app.get("/ecran")
async def ecran_page():
    """Ecran de l'abri (LED virtuelle) : /ecran?abri=ABRI-01"""
    return FileResponse(Path(__file__).parent / "ecran.html")


@app.get("/api/v1/abris")
async def liste_abris():
    with db() as c:
        rows = c.execute("SELECT * FROM abris_bus WHERE actif = 1 ORDER BY id").fetchall()
    return [dict(r) for r in rows]


@app.post("/api/v1/telemetry", dependencies=[Depends(check_key)])
async def telemetry(t: Telemetry):
    """Recoit la trame de la passerelle LoRa (ou du simulateur) et repond avec le message descendant."""
    ts = iso(parse_iso(t.horodatage)) if t.horodatage else iso(now_utc())
    with db() as c:
        if not c.execute("SELECT 1 FROM abris_bus WHERE id = ?", (t.id,)).fetchone():
            raise HTTPException(status_code=404, detail="Abri inconnu : " + t.id)
        c.execute(
            """INSERT INTO mesures_environnement
               (abri_id, horodatage, source, pm25, pm10, temperature_c, humidite_pct,
                pression_hpa, temp_ressentie_c, rssi, snr, seq)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                t.id,
                ts,
                t.source,
                t.pm25 if t.pm_ok else None,
                t.pm10 if t.pm_ok else None,
                t.t,
                t.h,
                t.p,
                t.at,
                t.rssi,
                t.snr,
                t.seq,
            ),
        )
    return {
        "ok": True,
        "downlink": {"id": t.id, "rain": 1 if STATE["rain_alert"] else 0},
    }


@app.post("/api/v1/bus/position", dependencies=[Depends(check_key)])
async def bus_position(p: BusPosition):
    ts = iso(parse_iso(p.horodatage)) if p.horodatage else iso(now_utc())
    with db() as c:
        c.execute(
            """INSERT INTO positions_bus (bus_id, ligne, horodatage, latitude, longitude,
                                          vitesse_kmh, cap_deg, precision_m)
               VALUES (?,?,?,?,?,?,?,?)""",
            (
                p.bus_id,
                p.ligne,
                ts,
                p.latitude,
                p.longitude,
                p.vitesse_kmh,
                p.cap_deg,
                p.precision_m,
            ),
        )
    return {"ok": True}


@app.get("/api/v1/bus/osmand")
async def bus_osmand(
    id: str,
    lat: float,
    lon: float,
    key: str = Query(""),
    timestamp: Optional[int] = None,
    speed: Optional[float] = None,
    bearing: Optional[float] = None,
    accuracy: Optional[float] = None,
    ligne: Optional[str] = None,
):
    """Compatible Traccar Client (protocole OsmAnd) : vitesse en noeuds, cle dans l'URL."""
    if not secrets.compare_digest(key, API_KEY):
        raise HTTPException(status_code=401, detail="Cle API invalide")
    ts = iso(datetime.fromtimestamp(timestamp, tz=timezone.utc)) if timestamp else iso(now_utc())
    kmh = speed * 1.852 if speed is not None else None
    with db() as c:
        c.execute(
            """INSERT INTO positions_bus (bus_id, ligne, horodatage, latitude, longitude,
                                          vitesse_kmh, cap_deg, precision_m)
               VALUES (?,?,?,?,?,?,?,?)""",
            (id, ligne, ts, lat, lon, kmh, bearing, accuracy),
        )
    return {"ok": True}


@app.post("/api/v1/trajets", dependencies=[Depends(check_key)])
async def enregistrer_trajet(tr: Trajet):
    """Alimente trajets_historiques (a automatiser en S3 par detection de passage)."""
    duree = int((parse_iso(tr.ts_arrivee) - parse_iso(tr.ts_depart)).total_seconds())
    if duree <= 0:
        raise HTTPException(status_code=422, detail="ts_arrivee doit suivre ts_depart")
    with db() as c:
        c.execute(
            """INSERT INTO trajets_historiques (bus_id, ligne, abri_depart_id, abri_arrivee_id,
                   ts_depart, ts_arrivee, duree_sec, distance_m, precip_mm_h)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (
                tr.bus_id,
                tr.ligne,
                tr.abri_depart_id,
                tr.abri_arrivee_id,
                iso(parse_iso(tr.ts_depart)),
                iso(parse_iso(tr.ts_arrivee)),
                duree,
                tr.distance_m,
                tr.precip_mm_h,
            ),
        )
    return {"ok": True, "duree_sec": duree}


def coeff_retard(c: sqlite3.Connection, precip_mm_h: float):
    """Coefficient issu de la boucle froide si assez de donnees, sinon valeur par defaut."""
    cls = classe_pluie(precip_mm_h)
    rows = {r["classe_pluie"]: r for r in c.execute("SELECT * FROM v_coeff_pluie")}
    ref, cur = rows.get("sec"), rows.get(cls)
    if cls == "sec":
        return 1.0, "historique" if ref and ref["n"] >= MIN_SAMPLES_COEFF else "defaut"
    if ref and cur and ref["n"] >= MIN_SAMPLES_COEFF and cur["n"] >= MIN_SAMPLES_COEFF:
        return cur["coeff_retard"], "historique"
    return DEFAULT_COEFF[cls], "defaut"


def smoothed_speed_kmh(rows) -> float:
    """Mediane des vitesses rapportees et de la vitesse deduite des positions (rows : du plus recent au plus ancien)."""
    cands = [r["vitesse_kmh"] for r in rows if r["vitesse_kmh"] is not None]
    if len(rows) >= 2:
        new, old = rows[0], rows[-1]
        dt = (parse_iso(new["horodatage"]) - parse_iso(old["horodatage"])).total_seconds()
        if dt >= 10:
            d = haversine_m(old["latitude"], old["longitude"], new["latitude"], new["longitude"])
            cands.append(d / dt * 3.6)
    v = statistics.median(cands) if cands else DEFAULT_SPEED_KMH
    return max(v, MIN_SPEED_KMH)


def eta_for_abri(c: sqlite3.Connection, abri, precip_mm_h: float) -> Optional[dict]:
    """ETA = distance x facteur_route / vitesse_lissee x coefficient_pluie ; on garde le bus le plus proche."""
    since = iso(now_utc() - timedelta(seconds=120))
    bus_ids = [
        r["bus_id"]
        for r in c.execute(
            "SELECT DISTINCT bus_id FROM positions_bus WHERE horodatage >= ?", (since,)
        )
    ]
    coeff, origine = coeff_retard(c, precip_mm_h)
    best = None
    for bus_id in bus_ids:
        rows = c.execute(
            "SELECT * FROM positions_bus WHERE bus_id = ? AND horodatage >= ? ORDER BY horodatage DESC LIMIT 6",
            (bus_id, since),
        ).fetchall()
        if not rows:
            continue
        last = rows[0]
        if abri["ligne_principale"] and last["ligne"] and abri["ligne_principale"] != last["ligne"]:
            continue  # autre ligne
        d = haversine_m(last["latitude"], last["longitude"], abri["latitude"], abri["longitude"])
        if last["cap_deg"] is not None and d > 50:  # le bus doit se diriger vers l'abri
            cap_abri = bearing_deg(
                last["latitude"], last["longitude"], abri["latitude"], abri["longitude"]
            )
            if angle_diff(last["cap_deg"], cap_abri) > 100:
                continue
        v = smoothed_speed_kmh(rows)
        eta_s = 0.0 if d < 30 else (d * ROAD_FACTOR) / (v / 3.6) * coeff
        cand = {
            "bus_id": bus_id,
            "distance_m": round(d),
            "vitesse_kmh": round(v, 1),
            "eta_min": round(eta_s / 60, 1),
            "coeff_pluie": coeff,
            "origine_coeff": origine,
        }
        if best is None or cand["eta_min"] < best["eta_min"]:
            best = cand
    return best


@app.get("/api/v1/abris/{abri_id}/attente")
async def attente(abri_id: str):
    meteo = STATE["meteo"] or {}
    with db() as c:
        abri = c.execute("SELECT * FROM abris_bus WHERE id = ?", (abri_id,)).fetchone()
        if not abri:
            raise HTTPException(status_code=404, detail="Abri inconnu")
        eta = eta_for_abri(c, abri, meteo.get("precipitation_mm", 0.0))
        m = c.execute("SELECT * FROM v_derniere_mesure WHERE abri_id = ?", (abri_id,)).fetchone()
    air = None
    if m and m["pm25"] is not None:
        niveau, msg = air_level(m["pm25"])
        air = {
            "pm25": m["pm25"],
            "niveau": niveau,
            "message": msg,
            "horodatage": m["horodatage"],
            "source": m["source"],
            "temperature_c": m["temperature_c"],
            "temp_ressentie_c": m["temp_ressentie_c"],
        }
    return {
        "abri": abri["nom"],
        "attente": eta or {"eta_min": None, "note": "Aucun bus proche detecte"},
        "air": air,
        "pluie_en_cours": STATE["rain_alert"],
    }


@app.post("/api/v1/ingest/open-meteo", dependencies=[Depends(check_key)])
async def ingest_now():
    return await ingest_open_meteo()


# =====================================================================
# 7. CAS 2 - ASSISTANT CITOYEN : calcul deterministe puis LLM
# =====================================================================
SYSTEM_PROMPT = """Tu es l'assistant citoyen de Lome (Togo). Tu aides a decider quoi faire aujourd'hui.
Regles strictes :
- Reponds en francais, ton chaleureux et concret, 120 a 180 mots, sans titres ni listes a rallonge.
- Utilise UNIQUEMENT les faits du JSON fourni. N'invente aucun horaire, lieu, prix ni chiffre.
- Si le JSON signale pluie probable ou air degrade, privilegie les lieux couverts et explique pourquoi en une phrase.
- Donne l'heure de depart conseillee exactement telle qu'elle figure dans le JSON, et mentionne l'attente du bus.
- Si un profil sensible est indique (femme enceinte, asthmatique, senior), adapte les conseils de prudence sans poser de diagnostic medical.
- Si aucune proposition n'est disponible, dis-le honnetement et suggere de reessayer plus tard.
- Termine par une action claire en une phrase."""


def nearest_abri(c: sqlite3.Connection, lat: float, lon: float):
    rows = c.execute("SELECT * FROM abris_bus WHERE actif = 1").fetchall()
    if not rows:
        return None
    return min(rows, key=lambda r: haversine_m(lat, lon, r["latitude"], r["longitude"]))


def air_context(c: sqlite3.Connection, abri) -> Optional[dict]:
    """Priorite a la mesure locale recente ; sinon modele Open-Meteo."""
    if abri:
        m = c.execute("SELECT * FROM v_derniere_mesure WHERE abri_id = ?", (abri["id"],)).fetchone()
        if (
            m
            and m["pm25"] is not None
            and (now_utc() - parse_iso(m["horodatage"])).total_seconds() < 1800
        ):
            return {"pm25": m["pm25"], "source": m["source"] + " " + abri["nom"]}
    mod = (STATE["meteo"] or {}).get("pm25_modele")
    return {"pm25": mod, "source": "open-meteo (modele)"} if mod is not None else None


def hhmm(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Hh%M")  # Lome = UTC+0


def plan_event(e, user, abri, coeff, eta_min, now: datetime) -> dict:
    debut = parse_iso(e["debut"])
    meteo_h = meteo_at(debut)
    out = {
        "titre": e["titre"],
        "lieu": e["lieu"],
        "categorie": e["categorie"],
        "couvert": bool(e["couvert"]),
        "prix": e["prix"],
        "debut": hhmm(debut),
        "proba_pluie_a_l_heure_pct": meteo_h["proba"] if meteo_h else None,
        "distance_km": None,
        "trajet_total_min": None,
        "depart_conseille": None,
        "deja_tard": False,
    }
    if e["latitude"] is None or e["longitude"] is None:
        return out
    d_evt = haversine_m(user["lat"], user["lon"], e["latitude"], e["longitude"]) * ROAD_FACTOR
    out["distance_km"] = round(d_evt / 1000, 1)
    if d_evt <= 800:
        total = d_evt / (WALK_KMH / 3.6) / 60  # a pied
    else:
        walk = 0.0
        if abri:
            walk = (
                haversine_m(user["lat"], user["lon"], abri["latitude"], abri["longitude"])
                * 1.2
                / (WALK_KMH / 3.6)
                / 60
            )
        attente = eta_min if eta_min is not None else 8.0  # defaut si aucun bus suivi
        total = walk + attente + d_evt / (DEFAULT_SPEED_KMH / 3.6) / 60 * coeff
    depart = debut - timedelta(minutes=total + 10)  # marge de 10 min
    if depart < now:
        out["deja_tard"] = True
        depart = now
    out["trajet_total_min"] = round(total)
    out["depart_conseille"] = hhmm(depart)
    return out


def score_event(p: dict, ctx: dict) -> float:
    s = 0.0
    if ctx["pluie_probable"] or ctx["air_degrade"]:
        s += 3 if p["couvert"] else -3
    elif (
        p["proba_pluie_a_l_heure_pct"] is not None
        and p["proba_pluie_a_l_heure_pct"] >= 60
        and not p["couvert"]
    ):
        s -= 2
    if p["distance_km"] is not None:
        s += max(0.0, 2 - p["distance_km"] / 5)  # bonus de proximite
    if p["deja_tard"]:
        s -= 1
    return s


async def forge_reponse(faits: dict, question: str) -> str:
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise HTTPException(status_code=503, detail="ANTHROPIC_API_KEY non configuree")
    llm = AsyncAnthropic()  # lit ANTHROPIC_API_KEY
    user_msg = f"""Question de l'usager : {question}

FAITS VERIFIES (JSON) :
{json.dumps(faits, ensure_ascii=False, indent=2)}"""
    msg = await llm.messages.create(
        model=LLM_MODEL,
        max_tokens=700,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_msg}],
    )
    return "".join(b.text for b in msg.content if b.type == "text").strip()


@app.post("/api/v1/assistant")
async def assistant(req: AssistantRequest):
    if STATE["meteo"] is None:
        await ingest_open_meteo()  # premier appel : on charge la meteo
    now = now_utc()
    meteo = STATE["meteo"]
    user = {"lat": req.latitude, "lon": req.longitude}
    seuil_air = 25 if req.profil else 35  # seuil plus strict si profil sensible

    with db() as c:
        abri = nearest_abri(c, req.latitude, req.longitude)
        air = air_context(c, abri)
        coeff, origine = coeff_retard(c, meteo["precipitation_mm"])
        eta = eta_for_abri(c, abri, meteo["precipitation_mm"]) if abri else None
        end_of_day = now.replace(hour=23, minute=59, second=59)
        events = c.execute(
            "SELECT * FROM evenements WHERE fin >= ? AND debut <= ? ORDER BY debut",
            (iso(now), iso(end_of_day)),
        ).fetchall()

    ctx = {
        "pluie_probable": meteo["precipitation_mm"] >= 0.1 or meteo["proba_pluie_3h_pct"] >= 60,
        "air_degrade": bool(air and air["pm25"] is not None and air["pm25"] >= seuil_air),
        "chaleur_forte": (meteo["temp_ressentie_c"] or 0) >= 38,
    }
    alertes = []
    if ctx["pluie_probable"]:
        alertes.append("Pluie en cours ou probable dans les 3 prochaines heures")
    if ctx["air_degrade"]:
        alertes.append("Air degrade : PM2.5 = %.0f ug/m3 (%s)" % (air["pm25"], air["source"]))
    if ctx["chaleur_forte"]:
        alertes.append("Chaleur ressentie forte : evitez les efforts en plein soleil")

    plans = [plan_event(e, user, abri, coeff, eta["eta_min"] if eta else None, now) for e in events]
    plans.sort(key=lambda p: score_event(p, ctx), reverse=True)
    faits = {
        "heure_actuelle": hhmm(now),
        "profil": req.profil,
        "meteo": {
            k: meteo[k]
            for k in (
                "temperature_c",
                "temp_ressentie_c",
                "humidite_pct",
                "proba_pluie_3h_pct",
                "pluie_prevue_3h_mm",
            )
        },
        "air": air,
        "alertes": alertes,
        "abri_le_plus_proche": None
        if not abri
        else {
            "nom": abri["nom"],
            "distance_m": round(
                haversine_m(req.latitude, req.longitude, abri["latitude"], abri["longitude"])
            ),
            "attente_bus_min": eta["eta_min"] if eta else None,
            "coefficient_pluie": coeff,
            "origine_coefficient": origine,
        },
        "propositions": plans[:4],
    }
    question = req.question or "Qu'est-ce que je vais pouvoir faire aujourd'hui ?"
    reponse = await forge_reponse(faits, question)
    return {
        "reponse": reponse,
        "faits": faits,
    }  # faits renvoyes : transparence et debogage


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000)
