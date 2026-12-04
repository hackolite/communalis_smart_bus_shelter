#!/usr/bin/env bash
# Scénario de démonstration en direct (section 4.3.4 du dossier technique).
# Usage : lancer le serveur dans un terminal, puis exécuter les étapes une à une.
# Sans matériel : ces curl jouent la passerelle à la main ; simulateur/simulateur.py (étape 6) la joue en continu.
set -euo pipefail

# 0. Démarrer le serveur (terminal 1)
# uvicorn main:app --port 8000

# 1. Santé + météo réelle ingérée (Open-Meteo)
curl -s localhost:8000/api/v1/health
curl -s -X POST localhost:8000/api/v1/ingest/open-meteo -H "X-API-Key: CHANGEZ-MOI"

# 2. Simuler une trame de l'abri (comme la passerelle LoRa le ferait)
curl -s -X POST localhost:8000/api/v1/telemetry -H "Content-Type: application/json" -H "X-API-Key: CHANGEZ-MOI" \
  -d '{"id":"ABRI-01","seq":1,"pm25":42.5,"pm10":80.1,"pm_ok":true,"t":33.4,"h":62,"p":1009.8,"at":38.1,"led":"ORANGE"}'
# 3. Position du bus à ~1 km de l'abri, se dirigeant vers lui (cap 0 = nord ; à ajuster)
curl -s -X POST localhost:8000/api/v1/bus/position -H "Content-Type: application/json" -H "X-API-Key: CHANGEZ-MOI" \
  -d '{"bus_id":"BUS-12","ligne":"L1","latitude":6.1635,"longitude":1.2135,"vitesse_kmh":15,"cap_deg":0}'

# 4. Temps d'attente réel pondéré par la pluie
curl -s localhost:8000/api/v1/abris/ABRI-01/attente

# 5. Cas 2 : l'assistant citoyen (position de l'usager : centre-ville)
curl -s -X POST localhost:8000/api/v1/assistant -H "Content-Type: application/json" \
  -d '{"latitude":6.1319,"longitude":1.2228,"profil":"femme enceinte"}'

# 6. Sans matériel, en continu : capteurs virtuels (Open-Meteo), bus virtuels et passerelle
# python ../simulateur/simulateur.py --bus 3 --pm25 45      # puis ouvrir localhost:8000/ecran?abri=ABRI-01
