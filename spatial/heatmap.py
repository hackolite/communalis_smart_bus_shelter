#!/usr/bin/env python3
"""
heatmap.py - Heatmap multi-abris de Lome par interpolation IDW

Usage :
    python heatmap.py                      # donnees SIMULEES (18 abris)
    python heatmap.py --n 20 --power 2     # 20 abris, exposant IDW 2
    python heatmap.py --db lome.db         # vraies mesures de la base froide (moyenne 24 h)
"""

import argparse
import base64
import csv
import io
import sqlite3

import branca.colormap as bcm
import folium
import numpy as np
from matplotlib import colors
from PIL import Image

CENTER = (6.1319, 1.2228)
# Emprise de la carte (approximative, a ajuster ; la cote est au sud)
SOUTH, NORTH, WEST, EAST = 6.125, 6.235, 1.19, 1.30
GRID = 160  # resolution de la grille (GRID x GRID)

TEMP_COLORS = ["#2c7bb6", "#abd9e9", "#ffffbf", "#fdae61", "#d7191c"]
PM_COLORS = ["#1a9850", "#ffd700", "#fd8d3c", "#e31a1c", "#7b3294"]
DELTA_COLORS = ["#2166ac", "#92c5de", "#f7f7f7", "#f4a582", "#b2182b"]

# Conversion degres -> km autour du centre (approximation locale suffisante a l'echelle d'une ville)
KM_LAT = 110.6
KM_LON = 111.32 * np.cos(np.radians(CENTER[0]))


def to_xy_km(lat, lon):
    return (np.asarray(lon) - CENTER[1]) * KM_LON, (np.asarray(lat) - CENTER[0]) * KM_LAT


# ---------------------------------------------------------------------
# 1. Donnees : simulees OU lues dans la base froide
# ---------------------------------------------------------------------
def simulate(n: int, seed: int = 42) -> dict:
    rng = np.random.default_rng(seed)
    lat = rng.uniform(6.135, 6.225, n)
    lon = rng.uniform(1.205, 1.285, n)
    veg = np.zeros(n, dtype=bool)
    veg[rng.choice(n, size=max(3, n // 3), replace=False)] = True  # ~1/3 des abris sont vegetalises

    x, y = to_xy_km(lat, lon)
    cx, cy = to_xy_km(6.1300, 1.2200)  # centre dense (marche)
    d_centre = np.hypot(x - cx, y - cy)

    # Temperature : base 33 C + surchauffe du centre dense + bruit, moins l'effet vegetal
    temp = 33.0 + 2.0 * np.exp(-d_centre / 4.0) + rng.normal(0, 0.35, n)
    temp -= np.where(veg, rng.uniform(1.4, 3.0, n), 0.0)

    # PM2.5 : gradient nord (poussiere) + pic au centre (trafic), reduit par la vegetation
    pm = 30 + 12 * (lat - 6.135) / 0.09 + 10 * np.exp(-d_centre / 3.0) + rng.normal(0, 4, n)
    pm *= np.where(veg, rng.uniform(0.80, 0.92, n), 1.0)

    return {
        "id": [f"SIM-{i + 1:02d}" for i in range(n)],
        "nom": [f"Abri simule {i + 1}" for i in range(n)],
        "lat": lat,
        "lon": lon,
        "veg": veg,
        "temp": temp,
        "pm25": np.clip(pm, 5, None),
        "source": "SIMULE",
    }


def load_from_db(path: str) -> dict:
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    rows = con.execute("""
        SELECT a.id, a.nom, a.latitude, a.longitude, a.statut,
               AVG(m.temperature_c) AS t, AVG(m.pm25) AS pm,
               SUM(m.source = 'capteur_virtuel') AS n_virtuel
        FROM abris_bus a
        JOIN mesures_environnement m
          ON m.abri_id = a.id AND m.source IN ('capteur_local', 'capteur_virtuel')
         AND m.horodatage >= strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-1 day')
        GROUP BY a.id
        HAVING t IS NOT NULL AND pm IS NOT NULL""").fetchall()
    if len(rows) < 3:
        raise SystemExit("Il faut au moins 3 abris avec des mesures des dernieres 24 h.")
    return {
        "id": [r["id"] for r in rows],
        "nom": [r["nom"] for r in rows],
        "lat": np.array([r["latitude"] for r in rows]),
        "lon": np.array([r["longitude"] for r in rows]),
        "veg": np.array([r["statut"] == "vegetalise" for r in rows]),
        "temp": np.array([r["t"] for r in rows]),
        "pm25": np.array([r["pm"] for r in rows]),
        "source": (
            "CAPTEURS VIRTUELS : Open-Meteo + simulateur (moyenne 24 h)"
            if any(r["n_virtuel"] for r in rows)
            else "MESURES REELLES (moyenne 24 h)"
        ),
    }


# ---------------------------------------------------------------------
# 2. Interpolation IDW (numpy pur, vectorisee)
# ---------------------------------------------------------------------
def idw(px, py, values, gx, gy, power: float = 2.0, eps: float = 1e-9):
    """px, py : coordonnees (km) des abris ; gx, gy : grilles (H, W) en km ; renvoie une grille (H, W)."""
    dx = gx[..., None] - px  # (H, W, n)
    dy = gy[..., None] - py
    d2 = dx**2 + dy**2 + eps
    w = 1.0 / d2 ** (power / 2.0)  # poids = 1 / d^p
    return (w * values).sum(axis=-1) / w.sum(axis=-1)


def make_grid():
    lats = np.linspace(NORTH, SOUTH, GRID)  # ligne 0 = nord (convention des images)
    lons = np.linspace(WEST, EAST, GRID)
    glon, glat = np.meshgrid(lons, lats)
    return to_xy_km(glat, glon)


# ---------------------------------------------------------------------
# 3. Rendu : champ -> PNG transparent -> couche folium
# ---------------------------------------------------------------------
def field_to_uri(field, vmin, vmax, hex_colors, alpha=0.62) -> str:
    cmap = colors.LinearSegmentedColormap.from_list("c", hex_colors)
    rgba = cmap(colors.Normalize(vmin, vmax)(field))
    rgba[..., 3] = alpha
    img = Image.fromarray((rgba * 255).astype(np.uint8))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def build_map(d: dict, power: float, out: str) -> None:
    px, py = to_xy_km(d["lat"], d["lon"])
    gx, gy = make_grid()
    temoin_mean = d["temp"][~d["veg"]].mean() if (~d["veg"]).any() else d["temp"].mean()

    layers = [
        (
            "Temperature (C)",
            idw(px, py, d["temp"], gx, gy, power),
            30.0,
            36.0,
            TEMP_COLORS,
            True,
        ),
        (
            "PM2.5 (ug/m3)",
            idw(px, py, d["pm25"], gx, gy, power),
            10.0,
            60.0,
            PM_COLORS,
            False,
        ),
        (
            "Ecart a la moyenne des abris temoins (C)",
            idw(px, py, d["temp"] - temoin_mean, gx, gy, power),
            -3.0,
            3.0,
            DELTA_COLORS,
            False,
        ),
    ]

    m = folium.Map(
        location=CENTER,
        zoom_start=12,
        tiles="https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png",
        attr="&copy; OpenStreetMap contributors &copy; CARTO",
    )
    bounds = [[SOUTH, WEST], [NORTH, EAST]]
    for name, field, vmin, vmax, palette, visible in layers:
        fg = folium.FeatureGroup(name=name, show=visible)
        folium.raster_layers.ImageOverlay(
            image=field_to_uri(field, vmin, vmax, palette), bounds=bounds, opacity=1.0
        ).add_to(fg)
        fg.add_to(m)

    fg_abris = folium.FeatureGroup(name="Abris bus", show=True)
    for i in range(len(d["id"])):
        veg = bool(d["veg"][i])
        html = (
            f"<b>{d['nom'][i]}</b><br>{'Vegetalise' if veg else 'Temoin'}<br>"
            f"Temp : {d['temp'][i]:.1f} C<br>PM2.5 : {d['pm25'][i]:.0f} ug/m3"
        )
        folium.CircleMarker(
            location=(float(d["lat"][i]), float(d["lon"][i])),
            radius=7,
            color="#1b5e20" if veg else "#333333",
            weight=2,
            fill=True,
            fill_color="#66bb6a" if veg else "#ffffff",
            fill_opacity=0.95,
            popup=folium.Popup(html, max_width=220),
        ).add_to(fg_abris)
    fg_abris.add_to(m)

    bcm.LinearColormap(TEMP_COLORS, vmin=30, vmax=36, caption="Temperature (C)").add_to(m)
    bcm.LinearColormap(PM_COLORS, vmin=10, vmax=60, caption="PM2.5 (ug/m3)").add_to(m)
    folium.LayerControl(collapsed=False).add_to(m)
    title = f'<div style="position:fixed;top:10px;left:50px;z-index:9999;background:#fffc;padding:6px 10px;border-radius:6px;font:14px sans-serif"><b>Lome - Heatmap multi-abris</b> | donnees : {d["source"]} | IDW p={power}</div>'
    m.get_root().html.add_child(folium.Element(title))
    m.save(out)


# ---------------------------------------------------------------------
# 4. Statistiques : l'ilot de fraicheur est-il visible ?
# ---------------------------------------------------------------------
def report(d: dict) -> None:
    veg, tem = d["veg"], ~d["veg"]
    print(
        f"Source : {d['source']} | abris : {len(d['id'])} (vegetalises : {veg.sum()}, temoins : {tem.sum()})"
    )
    if veg.any() and tem.any():
        dt = d["temp"][veg].mean() - d["temp"][tem].mean()
        dp = d["pm25"][veg].mean() - d["pm25"][tem].mean()
        print(f"Temperature moyenne vegetalise - temoin : {dt:+.2f} C")
        print(f"PM2.5 moyenne      vegetalise - temoin : {dp:+.1f} ug/m3")
    print(
        "Attention : une difference de moyennes n est pas une preuve (voir plan d experience S3)."
    )


def export_csv(d: dict, path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "nom", "lat", "lon", "statut", "temp_c", "pm25"])
        for i in range(len(d["id"])):
            w.writerow(
                [
                    d["id"][i],
                    d["nom"][i],
                    round(float(d["lat"][i]), 5),
                    round(float(d["lon"][i]), 5),
                    "vegetalise" if d["veg"][i] else "temoin",
                    round(float(d["temp"][i]), 2),
                    round(float(d["pm25"][i]), 1),
                ]
            )


def main():
    ap = argparse.ArgumentParser(description="Heatmap multi-abris (IDW)")
    ap.add_argument("--db", help="chemin de la base SQLite (sinon donnees simulees)")
    ap.add_argument("--n", type=int, default=18, help="nombre d abris simules (15 a 20)")
    ap.add_argument("--power", type=float, default=2.0, help="exposant IDW")
    ap.add_argument("--out", default="heatmap_lome.html")
    a = ap.parse_args()

    d = load_from_db(a.db) if a.db else simulate(a.n)
    report(d)
    build_map(d, a.power, a.out)
    export_csv(d, a.out.replace(".html", ".csv"))
    print("Carte ecrite :", a.out, "- ouvrez-la dans un navigateur.")


if __name__ == "__main__":
    main()
