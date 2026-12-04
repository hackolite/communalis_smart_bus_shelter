#!/usr/bin/env python3
"""Visuels SVG de l'atelier, dans le style des figures du livre.

Fond nuit (navy), nœuds lumineux, accents ambre : même langage graphique que
« Penser l'Espace, Déployer le Réel ». Usage : python tools/visuals.py
"""

from __future__ import annotations

import math
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "atelier" / "assets"

NAVY = "#0f2a3d"
NODE = "#163a52"
GRID = "#2f5a78"
BLUE = "#2f6f9f"
SKY = "#8fb3cc"
MIST = "#b9c9d4"
AMBER = "#e8a33d"
LEAF = "#6fbf8e"
HOT = "#f08c4a"
OFF = "#6f8696"  # matériel absent de l'atelier : grisé et barré
FONT = "Liberation Sans, Helvetica, Arial, sans-serif"


class Svg:
    def __init__(self, width: int, height: int) -> None:
        self.w, self.h = width, height
        self.parts: list[str] = []

    def add(self, fragment: str) -> None:
        self.parts.append(fragment)

    def background(self, seed: int = 7) -> None:
        self.add(f'<rect width="{self.w}" height="{self.h}" rx="18" fill="{NAVY}"/>')
        rnd = random.Random(seed)
        for x in range(20, self.w, 28):
            for y in range(20, self.h, 28):
                if rnd.random() < 0.55:
                    self.add(f'<circle cx="{x}" cy="{y}" r="1.2" fill="{GRID}" opacity=".7"/>')

    def text(
        self,
        x,
        y,
        s,
        size=14,
        color="#fff",
        weight="normal",
        anchor="middle",
        italic=False,
        strike=False,
    ):
        style = ' font-style="italic"' if italic else ""
        style += ' text-decoration="line-through"' if strike else ""
        self.add(
            f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{style}>{escape(s)}</text>'
        )

    def lines(
        self,
        x,
        y,
        items,
        size=13,
        color="#fff",
        gap=None,
        anchor="middle",
        weight="normal",
    ):
        gap = gap or size * 1.3
        for i, s in enumerate(items):
            self.text(x, y + i * gap, s, size, color, weight, anchor)

    def glow_node(self, x, y, r, color=BLUE, ring=AMBER):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r * 1.7}" fill="{color}" opacity=".14"/>')
        self.add(f'<circle cx="{x}" cy="{y}" r="{r * 1.3}" fill="{color}" opacity=".22"/>')
        self.add(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{NODE}" stroke="{ring}" stroke-width="2.5"/>'
        )

    def box(self, x, y, w, h, fill=NODE, stroke=GRID, rx=12, width=1.5, opacity=1.0):
        self.add(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}" opacity="{opacity}"/>'
        )

    def arrow(self, x1, y1, x2, y2, color=SKY, width=2.0, dash=""):
        ang = math.atan2(y2 - y1, x2 - x1)
        hx, hy = x2 - 10 * math.cos(ang), y2 - 10 * math.sin(ang)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(
            f'<line x1="{x1}" y1="{y1}" x2="{hx}" y2="{hy}" stroke="{color}" stroke-width="{width}"{d}/>'
        )
        p1 = (x2, y2)
        p2 = (hx + 5 * math.sin(ang), hy - 5 * math.cos(ang))
        p3 = (hx - 5 * math.sin(ang), hy + 5 * math.cos(ang))
        self.add(
            f'<polygon points="{p1[0]},{p1[1]} {p2[0]},{p2[1]} {p3[0]},{p3[1]}" fill="{color}"/>'
        )

    def save(self, name: str) -> Path:
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / name
        path.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}">' + "".join(self.parts) + "</svg>\n",
            encoding="utf-8",
        )
        return path


def boucle_abri() -> Path:
    """La boucle terrain du livre, maillon par maillon, sur l'abri bus."""
    s = Svg(1100, 470)
    s.background(3)
    s.text(
        550,
        44,
        "La boucle terrain appliquée à l'Abri Bus Intelligent",
        24,
        "#fff",
        "bold",
    )
    s.text(
        550,
        72,
        "Énergie → Capteur → Transmission → Modèle → Trigger → Action",
        15,
        AMBER,
    )
    s.text(
        550,
        98,
        "Version atelier (des PC et Internet) : barré = matériel absent · en clair = ce qui le remplace",
        12.5,
        SKY,
        italic=True,
    )
    # (maillon, matériel absent, ce que nous utilisons à la place, couleur)
    links = [
        ("ÉNERGIE", ["Panneau 20 W + LiFePO4"], ["PC sur secteur", "tampon anti-coupure"], LEAF),
        ("CAPTEUR", ["SDS011 · BME280"], ["Open-Meteo à l'abri", "bus virtuels (GPS)"], SKY),
        ("TRANSMISSION", ["LoRa → passerelle"], ["HTTPS, même JSON", "simulateur.py"], SKY),
        ("MODÈLE", [], ["seuils OMS", "T° ressentie", "ETA × k_pluie"], AMBER),
        ("TRIGGER", [], ["cycle 60 s", "PM2.5 ≥ 35", "pluie annoncée"], AMBER),
        ("ACTION", ["bandeau LED"], ["écran /ecran", "minutes d'attente"], HOT),
    ]
    xs = [100 + i * 180 for i in range(6)]
    y = 175
    for i, (title, absent, items, color) in enumerate(links):
        if i < 5:
            s.arrow(xs[i] + 44, y, xs[i + 1] - 46, y, SKY, 2.5)
        s.glow_node(xs[i], y, 36, color, color)
        s.text(xs[i], y + 6, str(i + 1), 22, "#fff", "bold")
        s.text(xs[i], y + 70, title, 14, color, "bold")
        for k, item in enumerate(absent):
            s.text(xs[i], y + 94 + k * 17, item, 12, OFF, strike=True)
        s.lines(xs[i], y + 94 + len(absent) * 17, items, 13, MIST)
    # Retour : la boucle froide calibre la boucle chaude
    s.add(
        f'<path d="M {xs[5]} 335 C {xs[5]} 420, {xs[0]} 420, {xs[0]} 335" fill="none" '
        f'stroke="{AMBER}" stroke-width="2" stroke-dasharray="6 6"/>'
    )
    s.box(330, 392, 440, 52, NODE, AMBER, 26)
    s.text(550, 415, "Boucle froide : la base historise et recalibre", 15, AMBER, "bold")
    s.text(
        550,
        434,
        "coefficient de pluie · effet végétal vs témoin · heatmap IDW",
        12.5,
        MIST,
    )
    return s.save("boucle_abri.svg")


def mois_4_sprints() -> Path:
    """Le mois en quatre sprints, quatre jalons, et les livrables."""
    s = Svg(1100, 520)
    s.background(11)
    s.text(550, 44, "Un mois, quatre sprints, quatre jalons", 24, "#fff", "bold")
    s.text(
        550,
        72,
        "On ne passe à la semaine suivante que si le jalon est franchi",
        15,
        AMBER,
    )
    sprints = [
        (
            "S1",
            "Cadrer & brancher",
            ["Canevas validé", "Matrice boucle", "Dépôt Git", "1er bout en bout"],
            "J1",
            "1 trame virtuelle en base",
        ),
        (
            "S2",
            "Adapter & fiabiliser",
            [
                ("Câblage + énergie", "Flux + budget d'appels"),
                ("Boîtier protégé", "Capteur virtuel honnête"),
                "Journal des pannes",
                ("API externe", "Tampon anti-coupure"),
            ],
            "J2",
            "48 h sans intervention",
        ),
        (
            "S3",
            "Collecter & analyser",
            [
                "Site + témoin",
                "≥ 5 jours de données",
                "Carte / graphique",
                "Note de limites",
            ],
            "J3",
            "vérité retrouvée",
        ),
        (
            "S4",
            "Valider & convaincre",
            [
                "5-10 retours usagers",
                "Démo reproductible",
                "Vidéo de secours",
                "Soutenance",
            ],
            "J4",
            "démo rejouable",
        ),
    ]
    x0, w, gap = 60, 230, 20
    s.add(f'<line x1="60" y1="420" x2="1040" y2="420" stroke="{GRID}" stroke-width="3"/>')
    for i, (code, title, items, gate, gate_txt) in enumerate(sprints):
        x = x0 + i * (w + gap)
        s.box(x, 105, w, 270, NODE, GRID, 14)
        s.add(f'<rect x="{x}" y="105" width="{w}" height="54" rx="14" fill="{BLUE}"/>')
        s.add(f'<rect x="{x}" y="140" width="{w}" height="19" fill="{BLUE}"/>')
        s.text(x + 22, 141, code, 22, AMBER, "bold", "start")
        s.text(x + 66, 140, title, 14.5, "#fff", "bold", "start")
        for j, item in enumerate(items):
            yy = 196 + j * 42
            s.add(
                f'<circle cx="{x + 26}" cy="{yy - 5}" r="6" fill="none" stroke="{LEAF}" stroke-width="2"/>'
            )
            if isinstance(item, tuple):  # (matériel absent, ce qui le remplace)
                s.text(x + 44, yy + 15, item[0], 11, OFF, "normal", "start", strike=True)
                item = item[1]
            s.text(x + 44, yy, item, 14.5, "#fff", "normal", "start")
        gx = x + w / 2
        s.glow_node(gx, 420, 22, AMBER, AMBER)
        s.text(gx, 426, gate, 15, "#fff", "bold")
        s.text(gx, 470, gate_txt, 13.5, AMBER, "bold")
        s.add(
            f'<line x1="{gx}" y1="375" x2="{gx}" y2="398" stroke="{AMBER}" stroke-width="2" stroke-dasharray="4 4"/>'
        )
    s.text(
        550,
        502,
        "Jalon franchi = preuve montrée (capture, log, fichier) — pas une promesse",
        13,
        SKY,
        italic=True,
    )
    return s.save("mois_4_sprints.svg")


def atelier_2h() -> Path:
    """Les six temps de l'atelier de deux heures."""
    s = Svg(1100, 300)
    s.background(5)
    s.text(550, 42, "L'atelier en 2 heures", 24, "#fff", "bold")
    blocks = [
        (15, "Accroche", "7h40 · le besoin", AMBER),
        (25, "Méthode", "boucle · 2 temporalités · 5 questions · métiers", SKY),
        (25, "Patron en direct", "abri · assistant · heatmap", LEAF),
        (15, "Le mois", "4 sprints · 4 jalons", AMBER),
        (30, "À vous", "canevas de transposition en équipe", HOT),
        (10, "Flash", "1 min / équipe", SKY),
    ]
    x, total, width = 50, 120, 1000
    t = 0
    for minutes, title, sub, color in blocks:
        w = width * minutes / total
        s.box(x + 2, 95, w - 4, 110, NODE, color, 12, 2)
        s.text(x + w / 2, 132, f"{minutes} min", 15, color, "bold")
        s.text(x + w / 2, 158, title, 16 if w > 120 else 13.5, "#fff", "bold")
        words = sub.split(" ")
        line, out = "", []
        limit = max(14, int(w / 7.2))
        for word in words:
            if len(line) + len(word) + 1 > limit:
                out.append(line)
                line = word
            else:
                line = (line + " " + word).strip()
        out.append(line)
        s.lines(x + w / 2, 180, out, 11.5, MIST, 14)
        s.text(x, 232, f"{t // 60}:{t % 60:02d}", 12, SKY, anchor="middle")
        t += minutes
        x += w
    s.text(x, 232, "2:00", 12, SKY, anchor="middle")
    s.text(
        550,
        272,
        "Théorie toujours accrochée au cas : chaque concept est montré sur l'abri bus ou l'assistant",
        13.5,
        AMBER,
        italic=True,
    )
    return s.save("atelier_2h.svg")


def idw_principe() -> Path:
    """Des points de mesure à un champ continu (interpolation IDW)."""
    s = Svg(1100, 430)
    s.background(9)
    s.text(
        550,
        42,
        "Spatial Intelligence : des points de mesure à une carte",
        23,
        "#fff",
        "bold",
    )
    rnd = random.Random(4)
    pts = [(rnd.uniform(110, 470), rnd.uniform(110, 380), rnd.uniform(28, 37)) for _ in range(14)]
    for px, py, val in pts:
        s.glow_node(px, py, 7, BLUE, AMBER if val > 33 else LEAF)
    s.text(290, 408, "14 abris mesurés (points)", 14, MIST)
    s.arrow(510, 245, 590, 245, AMBER, 3)
    s.text(550, 228, "IDW", 15, AMBER, "bold")

    def color(v: float) -> str:
        t = max(0.0, min(1.0, (v - 28) / 9))
        stops = [(47, 111, 159), (111, 191, 142), (232, 163, 61), (240, 89, 12)]
        k = t * (len(stops) - 1)
        i = min(int(k), len(stops) - 2)
        f = k - i
        c = [int(stops[i][j] + (stops[i + 1][j] - stops[i][j]) * f) for j in range(3)]
        return f"rgb({c[0]},{c[1]},{c[2]})"

    cell = 14
    for gx in range(620, 1000, cell):
        for gy in range(100, 390, cell):
            sx, sy = (gx - 620) + 110, (gy - 100) + 110
            num = den = 0.0
            for px, py, val in pts:
                d2 = (sx - px) ** 2 + (sy - py) ** 2 + 1
                num += val / d2
                den += 1 / d2
            s.add(
                f'<rect x="{gx}" y="{gy}" width="{cell}" height="{cell}" fill="{color(num / den)}" opacity=".85"/>'
            )
    for px, py, _ in pts:
        s.add(
            f'<circle cx="{px + 510}" cy="{py - 10}" r="4" fill="#fff" stroke="{NAVY}" stroke-width="1.5"/>'
        )
    s.text(810, 408, "un champ continu : où fait-il chaud ? où planter ?", 14, MIST)
    s.text(
        550,
        80,
        "valeur en un point = moyenne des abris pondérée par 1 / distance²",
        14,
        AMBER,
    )
    return s.save("idw_principe.svg")


def main() -> None:
    for build in (boucle_abri, mois_4_sprints, atelier_2h, idw_principe):
        print("OK ", build().relative_to(OUT.parents[1]))


if __name__ == "__main__":
    main()
