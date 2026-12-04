"""Génère un fichier d'événements « du jour » respectant le contrat JSON du Cas 2.

Usage :
    python data/make_demo_events.py            # écrit data/events_demo.json
    python -m http.server 8001 -d data         # sert le fichier
    export EVENTS_API_URL=http://localhost:8001/events_demo.json
"""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

LIEUX = [
    (
        "evt-001",
        "Concert live au maquis",
        "Maquis du Bord de mer",
        6.1270,
        1.2290,
        "concert",
        False,
        "2000 FCFA",
    ),
    (
        "evt-002",
        "Exposition photo : Lomé vue du ciel",
        "Centre culturel",
        6.1340,
        1.2190,
        "culture",
        True,
        "gratuit",
    ),
    (
        "evt-003",
        "Tournoi de football de quartier",
        "Terrain de Bè",
        6.1450,
        1.2400,
        "sport",
        False,
        "gratuit",
    ),
    (
        "evt-004",
        "Atelier cuisine togolaise",
        "Marché couvert",
        6.1297,
        1.2205,
        "culture",
        True,
        "3000 FCFA",
    ),
]


def main() -> None:
    maintenant = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    events = []
    for rang, (eid, titre, lieu, lat, lon, categorie, couvert, prix) in enumerate(LIEUX):
        debut = maintenant + timedelta(hours=2 + 2 * rang)
        events.append(
            {
                "id": eid,
                "titre": titre,
                "lieu": lieu,
                "lat": lat,
                "lon": lon,
                "debut": debut.isoformat(),
                "fin": (debut + timedelta(hours=2)).isoformat(),
                "categorie": categorie,
                "couvert": couvert,
                "prix": prix,
                "url": "https://example.org/" + eid,
            }
        )
    sortie = Path(__file__).with_name("events_demo.json")
    sortie.write_text(
        json.dumps({"events": events}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"{len(events)} événements écrits dans {sortie}")


if __name__ == "__main__":
    main()
