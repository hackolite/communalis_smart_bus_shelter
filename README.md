# Abri Bus Intelligent & Assistant Citoyen

**Le patron d'un projet terrain en 1 mois** : Spatial Intelligence, IoT frugal et Edge AI au service des usagers des transports de Lomé.

![L'abri bus intelligent à développer : toit solaire, afficheur bus / air / température, capteurs sous persiennes, mur végétal, borne de l'assistant](atelier/assets/abri_bus_intelligent.jpg)

*Le mobilier urbain à développer (visuel d'intention, image générée) : toit solaire (énergie), afficheur « prochain bus · qualité de l'air · température sous l'abri » (action), capteurs sous persiennes, mur végétal dont l'effet se mesure contre un abri témoin, borne de l'assistant citoyen.*

Ce dépôt sert à deux choses :

1. **Un système complet qui marche**, de bout en bout :
    - un abri bus qui mesure l'air et la chaleur, et qui le dit avec une LED (ou, sans matériel, un écran web) ;
    - un ETA du bus pondéré par la pluie ;
    - un assistant citoyen (le code calcule, le LLM verbalise) ;
    - une heatmap multi-abris.
2. **Le matériel pédagogique d'un atelier de 2 heures** qui explique comment mener un tel projet en un mois.

L'atelier s'inspire de la méthode du livre *« Penser l'Espace, Déployer le Réel »* de Loïc Lauréote.

## Le besoin, et l'atelier sans matériel

À un arrêt de Lomé, l'usager ne sait ni quand arrive le bus, ni si l'air est mauvais, ni si la pluie arrive. L'information existe pourtant (modèles météo, qualité de l'air, position des bus) ; elle n'arrive simplement pas **là où la décision se prend**.

Les étudiants de Lomé n'ont **que des ordinateurs et Internet** : ni capteurs, ni passerelle, ni bus équipés. On garde donc la boucle entière et on remplace chaque maillon matériel par un **jumeau logiciel** qui envoie au même backend les **mêmes trames JSON** :

| Maillon | Matériel (référence, absent de l'atelier) | Ce que les étudiants utilisent |
|---|---|---|
| Énergie | ~~solaire 20 W + LiFePO4~~ | PC sur secteur, tampon anti-coupure (`simulateur/tampon.jsonl`), budget d'appels Open-Meteo |
| Capteur air/chaleur | ~~SDS011, BME280~~ | **Open-Meteo** aux coordonnées de chaque abri, + effets locaux simulés |
| Capteur bus | ~~GPS du téléphone chauffeur~~ | **bus virtuels** qui poussent leur position toutes les 5 s |
| Transmission | ~~LoRa 868 → passerelle~~ | `simulateur/simulateur.py` → HTTPS, même JSON |
| Modèle · Trigger | seuils, ETA × k_pluie | **inchangés** |
| Action | ~~bandeau LED~~ | page **`/ecran`** (LED virtuelle) |

Chaque trame simulée est étiquetée `source = 'capteur_virtuel'`. Le simulateur cache une « vérité » (−1,8 °C à 14h sous l'abri végétalisé, coefficients de pluie) que la boucle froide doit **retrouver** : c'est un test de la chaîne, pas un résultat sur le monde réel. Le jour où le matériel arrive, on arrête le simulateur et on branche la passerelle ; rien d'autre ne change.

> Énergie → Capteur → Transmission → Modèle → Trigger → Action
> une boucle **chaude** (secondes : protéger maintenant) et une boucle **froide** (jours : décider pour demain).

## Les documents

| Document | Pour qui | PDF | Source |
|---|---|---|---|
| Présentation de l'atelier (38 slides) | l'animateur, projetée | [Presentation_Atelier_2h.pdf](atelier/presentation/Presentation_Atelier_2h.pdf) | [.md](atelier/presentation/Presentation_Atelier_2h.md) |
| Guide étudiant : les 13 livrables (pourquoi, quoi, comment, quand, où) | les étudiants | [Guide_Etudiant_Livrables.pdf](atelier/etudiants/Guide_Etudiant_Livrables.pdf) | [.md](atelier/etudiants/Guide_Etudiant_Livrables.md) |
| Guide animateur : déroulé minute par minute, plans B | l'animateur | [Guide_Animateur.pdf](atelier/Guide_Animateur.pdf) | [.md](atelier/Guide_Animateur.md) |
| Dossier technique : théorie, plans, base, code complet | tout le monde | [Dossier_Technique_Abri_Bus.pdf](docs/Dossier_Technique_Abri_Bus.pdf) | [.md](docs/Dossier_Technique.md) |
| Document d'origine (version initiale) | archive | [docs/source/](docs/source/) | — |

## L'atelier de 2 heures

| Horaire | Bloc |
|---|---|
| 0:00-0:15 | Accroche : 7h40, arrêt de bus, 36 °C ressentis ; le besoin : ce qu'on a, ce qu'on n'a pas, ce qu'on simule |
| 0:15-0:40 | La méthode : boucle terrain, 2 temporalités, 5 questions, matrice des métiers, toujours sur les cas |
| 0:40-1:05 | Le patron en direct, sur un PC : simulateur, écran, assistant, heatmap |
| 1:05-1:20 | Le mois : 4 sprints, 4 jalons, 13 livrables, grille d'évaluation |
| 1:20-1:50 | À vous : canevas de transposition en équipe |
| 1:50-2:00 | Restitution flash : une phrase-projet par équipe |

Le mois se déroule en quatre semaines, chacune fermée par un jalon :

| Semaine | Objectif | Jalon |
|---|---|---|
| S1 | Cadrer & brancher | **J1** : une trame du capteur virtuel (Open-Meteo, coordonnées de l'équipe) dans la base |
| S2 | Adapter & fiabiliser | **J2** : 48 h sans intervention, coupures rattrapées |
| S3 | Collecter & analyser | **J3** : l'analyse répond à la question réelle et retrouve la vérité du simulateur |
| S4 | Valider & convaincre | **J4** : la démo se rejoue sans vous |

## Organisation du dépôt

```text
.
├── firmware/
│   ├── node_abri/node_abri.ino        # nœud ESP32 : SDS011, BME280, LED WS2812B, LoRa
│   └── gateway_lora/gateway_lora.ino  # passerelle LoRa → HTTPS (+ alerte pluie descendante)
├── backend/
│   ├── main.py                        # FastAPI : télémétrie, GPS bus, ETA × pluie, Open-Meteo, assistant LLM
│   ├── schema.sql                     # base froide SQLite (vues v_coeff_pluie, v_effet_vegetal…)
│   ├── driver.html                    # mini-PWA GPS du chauffeur
│   ├── ecran.html                     # « LED virtuelle » de l'abri, servie sur /ecran
│   ├── demo.sh                        # scénario de démo avec curl (sans matériel)
│   ├── queries_demo.sql               # requêtes de la boucle froide
│   ├── postgis_migration.sql          # passage à PostGIS
│   ├── requirements.txt
│   └── .env.example
├── simulateur/
│   └── simulateur.py                  # terrain virtuel : capteurs Open-Meteo, bus simulés, passerelle + tampon
├── spatial/
│   ├── heatmap.py                     # heatmap IDW multi-abris (folium)
│   └── requirements.txt
├── data/
│   ├── events_example.json            # contrat JSON des événements (Cas 2)
│   └── make_demo_events.py            # génère data/events_demo.json « du jour »
├── tests/test_backend.py              # tests hors ligne (backend + simulateur ; météo et LLM simulés)
├── atelier/
│   ├── presentation/                  # slides (md + pdf)
│   ├── etudiants/                     # guide des livrables (md + pdf)
│   ├── Guide_Animateur.md / .pdf
│   └── assets/                        # schémas SVG, figures du livre (assets/livre/), visuel de l'abri (abri_bus_intelligent.jpg)
├── docs/
│   ├── Dossier_Technique.md / Dossier_Technique_Abri_Bus.pdf
│   └── source/                        # PDF d'origine
└── tools/
    ├── build_docs.py                  # Markdown → PDF (Mermaid, listings de code, charte)
    ├── visuals.py                     # génère les SVG de atelier/assets/
    └── style/                         # CSS A4 et slides
```

## Démarrage rapide

```bash
python -m venv .venv && . .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt

# Tests hors ligne (météo et LLM simulés)
pytest -q

# Backend
cd backend
cp .env.example .env && set -a && . ./.env && set +a
python ../data/make_demo_events.py
python -m http.server 8001 -d ../data &      # sert les événements du jour
uvicorn main:app --port 8000                 # terminal 1
./demo.sh                                    # terminal 2 : trame abri, bus, temps d'attente (curl)
cd ..

# Terrain virtuel (terminal 2) : remplace capteurs, passerelle et bus
python simulateur/simulateur.py --bus 3      # temps réel → ouvrir localhost:8000/ecran?abri=ABRI-01
python simulateur/simulateur.py --pm25 45    # « souffler sur le capteur » (--plus-chaud 8, --pluie 8, --pannes 0.05)
python simulateur/simulateur.py --historique 30 --graine 42   # 30 jours rejoués pour la boucle froide
python simulateur/simulateur.py --hors-ligne # sans Internet : météo synthétique

# Heatmap (données inventées, ou --db backend/lome.db pour la base, étiquetée « capteurs virtuels »)
python spatial/heatmap.py --n 18             # → heatmap_lome.html
```

Les deux sketches Arduino (`firmware/`), pour le jour où le matériel arrive, se compilent avec l'IDE Arduino ou `arduino-cli` pour ESP32. Les bibliothèques et le câblage sont détaillés dans la section 4.1 du dossier technique.

## Régénérer les PDF

Les PDF sont générés à partir des sources Markdown, ce qui assure une mise en page cohérente :

```bash
pip install -r tools/requirements.txt
npm i -g @mermaid-js/mermaid-cli          # ou : export MMDC=/chemin/vers/mmdc
python tools/visuals.py                   # (optionnel) régénère les SVG de atelier/assets/
python tools/build_docs.py                # tous les documents
python tools/build_docs.py guide          # ou un seul : dossier | presentation | guide | animateur
```

Il faut Google Chrome ou Chromium. Les marqueurs `<!-- listing: chemin -->` insèrent le code du dépôt dans le dossier technique : le PDF reste ainsi **toujours synchronisé avec le code**.

## Règles du terrain

- **Sécurité.** Batteries protégées, boîtier fermé. On ne pose jamais de matériel sur du mobilier public sans accord. Aux vrais arrêts : prudence au bord de la route, on se présente.
- **Données personnelles.** Position du chauffeur et retours d'usagers : consentement, minimisation, anonymisation.
- **Honnêteté des données.** Les seuils PM2.5 sont pédagogiques (inspirés de l'OMS 2021). Open-Meteo est un modèle, pas une mesure à l'arrêt ; tout ce qui est simulé est étiqueté. On ne dit jamais qu'un air est « sans danger ».

## Références

- Loïc Lauréote, *Penser l'Espace, Déployer le Réel : la méthode Spatial Intelligence, de l'atelier collaboratif au déploiement terrain*.
- Herbert A. Simon, *The Sciences of the Artificial* (1969).
- Mark Weiser, *The Computer for the 21st Century* (1991).
- Tim Brown, *Change by Design* (2009).
- Donella H. Meadows, *Thinking in Systems* (2008).
- Navi Radjou, Jaideep Prabhu, Simone Ahuja, *Jugaad Innovation* (2012).
