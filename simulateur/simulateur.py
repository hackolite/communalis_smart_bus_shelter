"""simulateur.py - Le terrain virtuel de l'atelier : des PC et Internet, rien d'autre.

Nous n'avons ni capteurs, ni passerelle LoRa, ni bus equipes. Ce script joue les
trois acteurs absents, sans changer la logique du systeme :

1. les noeuds abris (SDS011 + BME280)  -> CAPTEURS VIRTUELS alimentes par Open-Meteo
   (meteo + qualite de l'air reelles, a la position de chaque abri) ;
2. la passerelle LoRa                  -> le script POSTe la meme trame JSON sur
   /api/v1/telemetry, et la garde dans un tampon si le reseau tombe ;
3. le telephone du chauffeur           -> des BUS VIRTUELS roulent sur le trace de la
   ligne et poussent leur GPS toutes les 5 s sur /api/v1/bus/position.

Le backend ne voit aucune difference, sauf l'etiquette source = 'capteur_virtuel'
(honnetete des donnees). Le jour ou le materiel arrive, on arrete ce script.

Usage (backend lance sur http://localhost:8000) :
    python simulateur/simulateur.py                   # temps reel, Ctrl+C pour arreter
    python simulateur/simulateur.py --pm25 45         # "souffler sur le capteur" : air a 45 ug/m3
    python simulateur/simulateur.py --plus-chaud 6    # "doigt sur le BME280" : +6 C
    python simulateur/simulateur.py --pluie 8         # forte pluie sur le terrain : les bus ralentissent
    python simulateur/simulateur.py --historique 30   # boucle froide : rejoue les 30 derniers jours
    python simulateur/simulateur.py --hors-ligne      # plan B sans Internet : meteo synthetique
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

import httpx

# =====================================================================
# 1. LA "VERITE TERRAIN" DU MONDE SIMULE
#    Le simulateur connait ces valeurs ; le backend, lui, ne les connait pas.
#    La boucle froide doit les RETROUVER a partir des donnees : c'est le test
#    de votre chaine d'analyse (si elle ne retrouve pas -1,8 C a 14h, elle est fausse).
# =====================================================================
EFFET_VEGETAL_C = -1.8  # ecart de temperature sous l'abri vegetalise, au pic de 14h
K_PLUIE_VERITE = {"sec": 1.0, "faible": 1.15, "moderee": 1.35, "forte": 1.7}
VITESSE_BUS_KMH = 18.0  # vitesse moyenne par temps sec, hors pointe
FACTEUR_POINTE = 0.7  # 7h-9h et 17h-19h : les bus roulent 30 % moins vite
FACTEUR_PM_POINTE = 1.3  # hypothese : le trafic de pointe augmente les PM2.5 de 30 %
FACTEUR_PM_CENTRE = 1.2  # hypothese : +20 % en centre-ville (marche, trafic)
PIC_PM25_BUS = 15.0  # bouffee de diesel quand un bus passe a moins de 60 m de l'abri

# =====================================================================
# 2. CONFIGURATION
# =====================================================================
API_URL = os.getenv("SIM_API_URL", "http://localhost:8000")
API_KEY = os.getenv("API_KEY", "CHANGEZ-MOI")
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_AQ_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
CACHE_METEO_S = 600  # Open-Meteo se met a jour au mieux tous les quarts d'heure
PAS_GPS_S = 5  # le telephone du chauffeur envoie sa position toutes les 5 s
PAS_TRAME_S = 60  # le noeud abri envoie une trame par minute
PAUSE_TERMINUS_S = 120
TAMPON = Path(__file__).with_name("tampon.jsonl")

# Trace INDICATIF de la ligne L1 : Grand Marche -> Campus Universite.
# Exercice : remplacez-le par le vrai trace releve sur OpenStreetMap.
TRACE_L1 = [
    (6.1297, 1.2205),  # ABRI-03 Grand Marche
    (6.1340, 1.2190),
    (6.1395, 1.2178),
    (6.1450, 1.2170),
    (6.1520, 1.2160),
    (6.1590, 1.2150),
    (6.1650, 1.2142),
    (6.1700, 1.2140),
    (6.1721, 1.2141),  # ABRI-02 Campus (temoin)
    (6.1725, 1.2135),  # ABRI-01 Campus (vegetalise), terminus
]
TERMINUS_L1 = ("ABRI-03", "ABRI-01")

# Seuils PM2.5 (identiques au firmware et au backend) : couleur de la LED
NIVEAUX = [(15, "VERT"), (35, "JAUNE"), (55, "ORANGE"), (150, "ROUGE"), (math.inf, "VIOLET")]


# =====================================================================
# 3. OUTILS : temps, geometrie, pluie
# =====================================================================
def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_om(s: str) -> datetime:
    """Heure Open-Meteo ('2026-12-04T14:00', timezone=GMT). Lome = UTC+0."""
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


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


def classe_pluie(mm_h: float) -> str:
    if mm_h < 0.1:
        return "sec"
    if mm_h < 2.5:
        return "faible"
    if mm_h < 7.6:
        return "moderee"
    return "forte"


def heure_de_pointe(dt: datetime) -> bool:
    return dt.hour in (7, 8, 17, 18)


def niveau_led(pm25: float) -> str:
    return next(nom for limite, nom in NIVEAUX if pm25 <= limite)


# =====================================================================
# 4. LA METEO : Open-Meteo (reel) ou synthetique (plan B hors ligne)
# =====================================================================
VARS_METEO = (
    "temperature_2m,relative_humidity_2m,apparent_temperature,surface_pressure,precipitation"
)
VARS_AIR = "pm2_5,pm10"


def meteo_synthetique(dt: datetime, graine: int = 0) -> dict:
    """Une journee type de Lome, plausible mais FAUSSE : a n'utiliser que sans Internet."""
    cycle = math.sin(2 * math.pi * (dt.hour + dt.minute / 60 - 8) / 24)  # max a 14h
    harmattan = dt.month in (11, 12, 1, 2, 3)
    rng = random.Random(dt.toordinal() * 7919 + graine)  # meme pluie toute la journee
    jour_de_pluie = rng.random() < (0.15 if harmattan else 0.4)
    debut_pluie = rng.randint(13, 18)
    intensite = rng.choice([1.0, 4.0, 10.0])
    pluie = jour_de_pluie and debut_pluie <= dt.hour < debut_pluie + 2
    t = 27.5 + 4.5 * cycle - (2.0 if pluie else 0.0)
    h = 78 - 18 * cycle + (12 if pluie else 0)
    return {
        "t": round(t, 1),
        "h": round(min(h, 100), 1),
        "p": 1010.0,
        "at": round(t + 2.0 + (h - 60) * 0.06, 1),
        "precip": intensite if pluie else 0.0,
        "pm25": 45.0 if harmattan else 18.0,
        "pm10": 90.0 if harmattan else 35.0,
        "origine": "SYNTHETIQUE",
    }


class Meteo:
    """Donne la meteo a la position de chaque abri, avec cache et repli hors ligne."""

    def __init__(self, hors_ligne: bool = False, client: Optional[httpx.Client] = None):
        self.hors_ligne = hors_ligne
        self.client = client or httpx.Client(timeout=15)
        self.cache: dict[str, tuple[float, dict]] = {}
        self.alerte_donnee = False

    def _repli(self, ex: Exception) -> None:
        if not self.alerte_donnee:
            print(f"[meteo] Open-Meteo injoignable ({ex!r}) : repli sur la meteo SYNTHETIQUE")
            self.alerte_donnee = True

    def _get(self, url: str, params: dict) -> dict:
        r = self.client.get(url, params=params)
        r.raise_for_status()
        return r.json()

    def actuelle(self, abri: dict, dt: datetime) -> dict:
        if self.hors_ligne:
            return meteo_synthetique(dt)
        cle = abri["id"]
        if cle in self.cache and time.monotonic() - self.cache[cle][0] < CACHE_METEO_S:
            return self.cache[cle][1]
        pos = {"latitude": abri["latitude"], "longitude": abri["longitude"], "timezone": "GMT"}
        try:
            cur = self._get(OPEN_METEO_URL, {**pos, "current": VARS_METEO})["current"]
            air = self._get(OPEN_METEO_AQ_URL, {**pos, "current": VARS_AIR})["current"]
        except (httpx.HTTPError, KeyError, ValueError) as ex:
            self._repli(ex)
            return meteo_synthetique(dt)
        mesure = {
            "t": cur["temperature_2m"],
            "h": cur["relative_humidity_2m"],
            "p": cur["surface_pressure"],
            "at": cur["apparent_temperature"],
            "precip": cur["precipitation"] or 0.0,
            "pm25": air["pm2_5"],
            "pm10": air["pm10"],
            "origine": "OPEN-METEO",
        }
        self.cache[cle] = (time.monotonic(), mesure)
        return mesure

    def historique(self, abri: dict, jours: int) -> list[tuple[datetime, dict]]:
        """Serie horaire des `jours` derniers jours (Open-Meteo accepte jusqu'a 92 jours)."""
        if not self.hors_ligne:
            pos = {"latitude": abri["latitude"], "longitude": abri["longitude"], "timezone": "GMT"}
            commun = {**pos, "past_days": jours, "forecast_days": 1}
            try:
                hm = self._get(OPEN_METEO_URL, {**commun, "hourly": VARS_METEO})["hourly"]
                ha = self._get(OPEN_METEO_AQ_URL, {**commun, "hourly": VARS_AIR})["hourly"]
                return fusionner_horaires(hm, ha)
            except (httpx.HTTPError, KeyError, ValueError) as ex:
                self._repli(ex)
        debut = now_utc().replace(minute=0, second=0, microsecond=0) - timedelta(days=jours)
        instants = [debut + timedelta(hours=k) for k in range(jours * 24 + 24)]
        return [(t, meteo_synthetique(t)) for t in instants]


def fusionner_horaires(hm: dict, ha: dict) -> list[tuple[datetime, dict]]:
    """Assemble les series horaires meteo et qualite de l'air d'Open-Meteo."""
    air = dict(zip(ha["time"], zip(ha["pm2_5"], ha["pm10"])))
    serie = []
    for i, t in enumerate(hm["time"]):
        pm25, pm10 = air.get(t, (None, None))
        if hm["temperature_2m"][i] is None or pm25 is None:
            continue  # heure manquante : on ne l'invente pas
        mesure = {
            "t": hm["temperature_2m"][i],
            "h": hm["relative_humidity_2m"][i],
            "p": hm["surface_pressure"][i],
            "at": hm["apparent_temperature"][i],
            "precip": hm["precipitation"][i] or 0.0,
            "pm25": pm25,
            "pm10": pm10 if pm10 is not None else pm25 * 2,
            "origine": "OPEN-METEO",
        }
        serie.append((parse_om(t), mesure))
    return serie


def interpoler(serie: list[tuple[datetime, dict]], dt: datetime) -> Optional[dict]:
    """Valeur a l'instant dt, par interpolation lineaire entre deux heures."""
    for (t0, m0), (t1, m1) in zip(serie, serie[1:]):
        if t0 <= dt <= t1:
            w = (dt - t0).total_seconds() / (t1 - t0).total_seconds()
            out = {k: m0[k] + w * (m1[k] - m0[k]) for k in m0 if k != "origine"}
            out["origine"] = m0["origine"]
            return out
    return None


# =====================================================================
# 5. LE CAPTEUR VIRTUEL : ce que mesurerait le noeud abri
# =====================================================================
@dataclass
class Forcages:
    """Les gestes de la demo, sans materiel."""

    pm25: Optional[float] = None  # "souffler sur le SDS011"
    plus_chaud: float = 0.0  # "un doigt sur le BME280"
    pluie: Optional[float] = None  # pluie imposee sur le terrain (mm/h)
    pannes: float = 0.0  # probabilite de panne par trame (0 a 1)


def effet_vegetal(abri: dict, dt: datetime) -> float:
    """Ecart de T sous un abri vegetalise : maximal a 14h, nul la nuit."""
    if abri.get("statut") != "vegetalise":
        return 0.0
    soleil = math.sin(math.pi * (dt.hour + dt.minute / 60 - 8) / 12)  # de 8h a 20h
    return EFFET_VEGETAL_C * max(soleil, 0.0)


def trame_abri(
    abri: dict,
    base: dict,
    dt: datetime,
    seq: int,
    rng: random.Random,
    forcages: Forcages,
    bus_proche: bool = False,
) -> Optional[dict]:
    """Construit la trame JSON du noeud ESP32 (meme format que firmware/node_abri)."""
    if forcages.pannes and rng.random() < forcages.pannes / 2:
        return None  # trame perdue (radio, coupure) : un trou dans la courbe
    pm_ok = not (forcages.pannes and rng.random() < forcages.pannes / 2)

    pm25 = base["pm25"] * (FACTEUR_PM_POINTE if heure_de_pointe(dt) else 1.0)
    if (abri.get("quartier") or "").lower() == "centre-ville":
        pm25 *= FACTEUR_PM_CENTRE
    if bus_proche:
        pm25 += PIC_PM25_BUS
    if forcages.pm25 is not None:
        pm25 = forcages.pm25
    pm25 = max(0.0, pm25 * rng.gauss(1.0, 0.08))  # bruit d'un capteur low-cost

    delta_t = effet_vegetal(abri, dt) + forcages.plus_chaud
    return {
        "id": abri["id"],
        "seq": seq,
        "pm25": round(pm25, 1),
        "pm10": round(base["pm10"] * pm25 / max(base["pm25"], 0.1), 1),
        "pm_ok": pm_ok,
        "t": round(base["t"] + delta_t + rng.gauss(0, 0.3), 1),
        "h": round(min(100.0, base["h"] + rng.gauss(0, 1.5)), 1),
        "p": round(base["p"] + rng.gauss(0, 0.3), 1),
        "at": round(base["at"] + delta_t + rng.gauss(0, 0.3), 1),
        "led": niveau_led(pm25) if pm_ok else "GRIS",
        "source": "capteur_virtuel",
        "horodatage": iso(dt),
    }


# =====================================================================
# 6. LE BUS VIRTUEL : ce qu'enverrait le telephone du chauffeur
# =====================================================================
class Trace:
    def __init__(self, points: list[tuple[float, float]]):
        self.points = points
        self.cumul = [0.0]
        for (a, b), (c, d) in zip(points, points[1:]):
            self.cumul.append(self.cumul[-1] + haversine_m(a, b, c, d))
        self.longueur = self.cumul[-1]

    def position(self, d: float, sens: int) -> tuple[float, float, float]:
        """(lat, lon, cap) a la distance d du debut du trace, dans le sens de marche."""
        d = min(max(d, 0.0), self.longueur)
        i = max(k for k in range(len(self.cumul) - 1) if self.cumul[k] <= d)
        (la1, lo1), (la2, lo2) = self.points[i], self.points[i + 1]
        w = (d - self.cumul[i]) / max(self.cumul[i + 1] - self.cumul[i], 1e-9)
        lat, lon = la1 + w * (la2 - la1), lo1 + w * (lo2 - lo1)
        if sens > 0:
            return lat, lon, bearing_deg(la1, lo1, la2, lo2)
        return lat, lon, bearing_deg(la2, lo2, la1, lo1)


class BusVirtuel:
    def __init__(self, bus_id: str, ligne: str, trace: Trace, d: float, sens: int, rng):
        self.bus_id, self.ligne, self.trace = bus_id, ligne, trace
        self.d, self.sens, self.rng = d, sens, rng
        self.ts_depart: Optional[datetime] = None  # inconnu tant qu'on n'a pas quitte un terminus
        self.pause_s = 0.0
        self.alea = 1.0
        self.precip_cumul, self.n_pas = 0.0, 0
        self.vitesse_kmh = 0.0

    def vitesse_vraie(self, dt: datetime, precip: float) -> float:
        v = VITESSE_BUS_KMH * (FACTEUR_POINTE if heure_de_pointe(dt) else 1.0)
        return v * self.alea / K_PLUIE_VERITE[classe_pluie(precip)]

    def avancer(self, dt: datetime, pas_s: float, precip: float) -> Optional[dict]:
        """Fait rouler le bus pendant pas_s secondes ; renvoie un trajet s'il arrive au terminus."""
        if self.pause_s > 0:
            self.pause_s -= pas_s
            self.vitesse_kmh = 0.0
            if self.pause_s <= 0:  # depart du terminus
                self.ts_depart, self.precip_cumul, self.n_pas = dt, 0.0, 0
                self.alea = math.exp(self.rng.gauss(0, 0.1))  # chaque trajet est different
            return None
        self.vitesse_kmh = self.vitesse_vraie(dt, precip) * self.rng.uniform(0.85, 1.15)
        self.precip_cumul, self.n_pas = self.precip_cumul + precip, self.n_pas + 1
        self.d += self.sens * self.vitesse_kmh / 3.6 * pas_s
        if 0.0 < self.d < self.trace.longueur:
            return None
        self.d = min(max(self.d, 0.0), self.trace.longueur)  # terminus atteint
        trajet = None
        if self.ts_depart is not None:
            depart, arrivee = TERMINUS_L1 if self.sens > 0 else TERMINUS_L1[::-1]
            trajet = {
                "bus_id": self.bus_id,
                "ligne": self.ligne,
                "abri_depart_id": depart,
                "abri_arrivee_id": arrivee,
                "ts_depart": iso(self.ts_depart),
                "ts_arrivee": iso(dt),
                "distance_m": round(self.trace.longueur, 1),
                "precip_mm_h": round(self.precip_cumul / max(self.n_pas, 1), 2),
            }
        self.sens, self.pause_s = -self.sens, PAUSE_TERMINUS_S
        return trajet

    def position_gps(self, dt: datetime) -> dict:
        lat, lon, cap = self.trace.position(self.d, self.sens)
        return {
            "bus_id": self.bus_id,
            "ligne": self.ligne,
            "latitude": round(lat + self.rng.gauss(0, 4e-5), 6),  # ~ 5 m d'imprecision GPS
            "longitude": round(lon + self.rng.gauss(0, 4e-5), 6),
            "vitesse_kmh": round(self.vitesse_kmh, 1),
            "cap_deg": round(cap),
            "precision_m": round(self.rng.uniform(4, 15), 1),
            "horodatage": iso(dt),
        }


# =====================================================================
# 7. LA PASSERELLE VIRTUELLE : envoi HTTPS + tampon si le reseau tombe
# =====================================================================
class Passerelle:
    """Store-and-forward : rien n'est perdu pendant un delestage ou une coupure Internet."""

    def __init__(self, client: httpx.Client, cle: str = API_KEY, tampon: Path = TAMPON):
        self.client, self.cle, self.tampon = client, cle, tampon
        self.hors_ligne = False

    def _post(self, chemin: str, corps: dict) -> httpx.Response:
        return self.client.post(chemin, json=corps, headers={"X-API-Key": self.cle})

    def envoyer(self, chemin: str, corps: dict) -> Optional[dict]:
        try:
            r = self._post(chemin, corps)
        except httpx.TransportError:
            r = None
        if r is None or r.status_code >= 500:
            with self.tampon.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"chemin": chemin, "corps": corps}) + "\n")
            if not self.hors_ligne:
                print(
                    f"[passerelle] backend injoignable : messages mis en tampon ({self.tampon.name})"
                )
            self.hors_ligne = True
            return None
        self.hors_ligne = False
        if r.status_code >= 400:
            print(f"[passerelle] {chemin} refuse ({r.status_code}) : {r.text[:120]}")
            return None
        return r.json()

    def vider_tampon(self, max_n: int = 500) -> int:
        """Renvoie les messages en attente, dans l'ordre ; s'arrete a la premiere erreur."""
        if not self.tampon.exists():
            return 0
        lignes = self.tampon.read_text(encoding="utf-8").splitlines()
        envoyes = 0
        for ligne in lignes[:max_n]:
            item = json.loads(ligne)
            try:
                r = self._post(item["chemin"], item["corps"])
            except httpx.TransportError:
                break
            if r.status_code >= 500:
                break
            envoyes += 1
        reste = lignes[envoyes:]
        if reste:
            self.tampon.write_text("\n".join(reste) + "\n", encoding="utf-8")
        else:
            self.tampon.unlink()
        return envoyes


# =====================================================================
# 8. LA SIMULATION
# =====================================================================
class Simulation:
    def __init__(
        self,
        passerelle: Passerelle,
        meteo: Meteo,
        abris: list[dict],
        forcages: Forcages,
        n_bus: int = 2,
        graine: int = 42,
    ):
        self.passerelle, self.meteo, self.forcages = passerelle, meteo, forcages
        self.abris = abris
        self.rng = random.Random(graine)
        self.seq = {a["id"]: 0 for a in abris}
        self.trace = Trace(TRACE_L1)
        self.bus = [
            BusVirtuel(
                f"BUS-{12 + i}",
                "L1",
                self.trace,
                d=self.trace.longueur * i / max(n_bus, 1),
                sens=1 if i % 2 == 0 else -1,
                rng=self.rng,
            )
            for i in range(n_bus)
        ]
        self.reference = next((a for a in abris if a["id"] == TERMINUS_L1[0]), abris[0])

    def pluie(self, dt: datetime) -> float:
        if self.forcages.pluie is not None:
            return self.forcages.pluie
        return self.meteo.actuelle(self.reference, dt)["precip"]

    def pas_bus(self, dt: datetime, pas_s: float = PAS_GPS_S) -> list[dict]:
        precip, trajets = self.pluie(dt), []
        for bus in self.bus:
            trajet = bus.avancer(dt, pas_s, precip)
            self.passerelle.envoyer("/api/v1/bus/position", bus.position_gps(dt))
            if trajet:
                self.passerelle.envoyer("/api/v1/trajets", trajet)
                trajets.append(trajet)
        return trajets

    def bus_proche(self, abri: dict, rayon_m: float = 60) -> bool:
        for bus in self.bus:
            lat, lon, _ = self.trace.position(bus.d, bus.sens)
            if haversine_m(lat, lon, abri["latitude"], abri["longitude"]) < rayon_m:
                return True
        return False

    def pas_abris(self, dt: datetime) -> list[dict]:
        trames = []
        for abri in self.abris:
            base = self.meteo.actuelle(abri, dt)
            self.seq[abri["id"]] += 1
            seq = self.seq[abri["id"]]
            trame = trame_abri(abri, base, dt, seq, self.rng, self.forcages, self.bus_proche(abri))
            if trame is None:
                continue
            reponse = self.passerelle.envoyer("/api/v1/telemetry", trame)
            trame["downlink"] = (reponse or {}).get("downlink")
            trames.append(trame)
        return trames


def temps_reel(sim: Simulation, duree_s: Optional[float]) -> None:
    print(
        f"[sim] temps reel : {len(sim.abris)} abris virtuels, {len(sim.bus)} bus virtuels. "
        "Ctrl+C pour arreter."
    )
    debut, derniere_trame = time.monotonic(), -math.inf
    while duree_s is None or time.monotonic() - debut < duree_s:
        top = time.monotonic()
        dt = now_utc()
        rattrapes = sim.passerelle.vider_tampon()
        if rattrapes:
            print(f"[passerelle] reseau revenu : {rattrapes} messages renvoyes depuis le tampon")
        for tr in sim.pas_bus(dt):
            print(
                f"[bus] {tr['bus_id']} {tr['abri_depart_id']} -> {tr['abri_arrivee_id']}, "
                f"pluie {tr['precip_mm_h']} mm/h : trajet enregistre"
            )
        if top - derniere_trame >= PAS_TRAME_S:
            derniere_trame = top
            for t in sim.pas_abris(dt):
                pluie = "pluie annoncee" if (t["downlink"] or {}).get("rain") else "sec"
                print(
                    f"[abri] {dt:%H:%M:%S} {t['id']} PM2.5={t['pm25']:5.1f} T={t['t']:4.1f} "
                    f"ressentie={t['at']:4.1f} LED={t['led']:<6} serveur : {pluie}"
                )
            etat = " | ".join(
                f"{b.bus_id} {b.d / sim.trace.longueur:4.0%} {b.vitesse_kmh:4.1f} km/h"
                for b in sim.bus
            )
            print(f"[bus]  {etat}")
        time.sleep(max(0.0, PAS_GPS_S - (time.monotonic() - top)))


def historique(sim: Simulation, jours: int, pas_min: int = 10) -> dict:
    """Rejoue les derniers jours : meteo reelle (Open-Meteo) + trajets de bus simules."""
    fin = now_utc()
    debut = fin - timedelta(days=jours)
    series = {a["id"]: sim.meteo.historique(a, jours) for a in sim.abris}
    n_trames = n_trajets = 0
    for abri in sim.abris:
        serie = series[abri["id"]]
        origine = serie[0][1]["origine"] if serie else "-"
        print(f"[historique] {abri['id']} : {len(serie)} heures de meteo ({origine})")
        dt = debut
        while dt <= fin:
            base = interpoler(serie, dt)
            if base:
                sim.seq[abri["id"]] += 1
                trame = trame_abri(abri, base, dt, sim.seq[abri["id"]], sim.rng, sim.forcages)
                if trame and sim.passerelle.envoyer("/api/v1/telemetry", trame) is not None:
                    n_trames += 1
            dt += timedelta(minutes=pas_min)

    # Un depart toutes les 20 min de 6h a 21h ; la pluie est celle (reelle) de l'heure du depart
    bus = BusVirtuel("BUS-HIST", "L1", sim.trace, 0.0, 1, sim.rng)
    jour = debut.replace(hour=0, minute=0, second=0, microsecond=0)
    while jour < fin:
        depart = jour.replace(hour=6)
        while depart.hour < 21:
            base = interpoler(series[sim.reference["id"]], depart)
            if base:
                precip = sim.forcages.pluie if sim.forcages.pluie is not None else base["precip"]
                bus.alea = math.exp(sim.rng.gauss(0, 0.1))
                duree_s = sim.trace.longueur / (bus.vitesse_vraie(depart, precip) / 3.6)
                arrivee = depart + timedelta(seconds=duree_s)
                if debut <= depart and arrivee <= fin:
                    aller = n_trajets % 2 == 0
                    trajet = {
                        "bus_id": bus.bus_id,
                        "ligne": "L1",
                        "abri_depart_id": TERMINUS_L1[0] if aller else TERMINUS_L1[1],
                        "abri_arrivee_id": TERMINUS_L1[1] if aller else TERMINUS_L1[0],
                        "ts_depart": iso(depart),
                        "ts_arrivee": iso(arrivee),
                        "distance_m": round(sim.trace.longueur, 1),
                        "precip_mm_h": round(precip, 2),
                    }
                    if sim.passerelle.envoyer("/api/v1/trajets", trajet) is not None:
                        n_trajets += 1
            depart += timedelta(minutes=20)
        jour += timedelta(days=1)

    print(f"[historique] {n_trames} trames et {n_trajets} trajets envoyes sur {jours} jours.")
    print(f"[verite] effet vegetal = {EFFET_VEGETAL_C} C a 14h ; k_pluie = {K_PLUIE_VERITE}")
    print("[verite] Votre boucle froide (v_effet_vegetal, v_coeff_pluie) les retrouve-t-elle ?")
    return {"trames": n_trames, "trajets": n_trajets}


# =====================================================================
# 9. LIGNE DE COMMANDE
# =====================================================================
def main(argv: Optional[list[str]] = None) -> None:
    ap = argparse.ArgumentParser(description="Terrain virtuel : capteurs, passerelle, bus simules")
    ap.add_argument("--api", default=API_URL, help="URL du backend (defaut %(default)s)")
    ap.add_argument("--bus", type=int, default=2, help="nombre de bus virtuels sur la ligne L1")
    ap.add_argument("--pm25", type=float, help="force la PM2.5 (ug/m3) : 'souffler sur le capteur'")
    ap.add_argument("--plus-chaud", type=float, default=0.0, help="+N C : 'doigt sur le BME280'")
    ap.add_argument("--pluie", type=float, help="impose la pluie sur le terrain (mm/h)")
    ap.add_argument("--pannes", type=float, default=0.0, help="probabilite de panne par trame")
    ap.add_argument("--hors-ligne", action="store_true", help="meteo synthetique, sans Open-Meteo")
    ap.add_argument("--historique", type=int, metavar="JOURS", help="rejoue N jours (max 92)")
    ap.add_argument("--pas", type=int, default=10, help="pas des trames historiques (minutes)")
    ap.add_argument("--duree", type=float, help="duree du temps reel en secondes (defaut : infini)")
    ap.add_argument("--graine", type=int, default=42, help="graine aleatoire (reproductible)")
    args = ap.parse_args(argv)

    client = httpx.Client(base_url=args.api, timeout=10)
    try:
        abris = client.get("/api/v1/abris").raise_for_status().json()
    except httpx.HTTPError as ex:
        sys.exit(
            f"Backend injoignable sur {args.api} ({ex!r}). Lancez : uvicorn main:app --port 8000"
        )

    forcages = Forcages(args.pm25, args.plus_chaud, args.pluie, args.pannes)
    meteo = Meteo(args.hors_ligne)
    sim = Simulation(Passerelle(client), meteo, abris, forcages, args.bus, args.graine)
    try:
        if args.historique:
            historique(sim, min(args.historique, 92), args.pas)
        else:
            temps_reel(sim, args.duree)
    except KeyboardInterrupt:
        print("\n[sim] arret demande.")


if __name__ == "__main__":
    main()
