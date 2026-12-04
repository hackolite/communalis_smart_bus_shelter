<div class="cover" markdown>
<div class="kicker">Bootcamp de Lomé · Spatial Intelligence · IoT frugal</div>

# Abri Bus Intelligent & Assistant Citoyen

## Dossier technique de référence : le patron complet d'un projet terrain d'un mois

Un prototype **de bout en bout** : Pourquoi, Quoi, Où, Comment, plans, base de données et code.
Il sert de **patron** que chaque équipe transpose ensuite à son propre terrain.

<img src="../atelier/assets/boucle_abri.svg" alt="La boucle terrain appliquée à l'abri bus">

<div class="foot">Méthode inspirée de « Penser l'Espace, Déployer le Réel » (Loïc Lauréote) · Dépôt communalis_smart_bus_shelter</div>
</div>

# Sommaire

<div class="toc" markdown>

- **0. Mode d'emploi du document**
- **1. Cadre théorique et pédagogique**
    - 1.1 Ancrage théorique : Weiser et Simon
    - 1.2 Ancrage territorial : Lomé
    - 1.3 Boucle chaude et boucle froide
    - 1.4 Pourquoi / Quoi / Où / Comment
- **2. Deux cas d'usage interconnectés**
    - 2.1 Vue d'ensemble
    - 2.2 Cas 1 : l'Abri Bus Intelligent
    - 2.3 Cas 2 : l'Assistant Citoyen
- **3. Matrice complète du système**
    - Seuils sanitaires du prototype
- **4. Dossier technique et code**
    - 4.1 Matériel et firmware ESP32
    - 4.2 Base de données froide
    - 4.3 Backend Python (Cas 1 + Cas 2 + LLM)
    - 4.4 Heatmap multi-abris (Spatial Intelligence)
    - 4.5 Terrain virtuel : l'atelier sans matériel
- **5. Séance de lancement et feuille de route**
    - 5.1 Préparation
    - 5.2 Chronogramme de la démo intégrale
    - 5.3 Canevas de transposition
    - 5.4 Feuille de route sur 4 semaines
    - 5.5 Règles de bonne conduite terrain
- **Annexes : code source complet**

</div>

## 0. Mode d'emploi du document

**Public :** étudiants de bootcamp (Python, notions d'électronique, SQL de base).
**Objectif :** montrer un prototype complet de bout en bout qui sert de **patron** pour un projet terrain d'un mois.

| Fichier du dépôt | Rôle |
|---|---|
| `firmware/node_abri/node_abri.ino` | Nœud ESP32 : capteurs, LED, émission LoRa |
| `firmware/gateway_lora/gateway_lora.ino` | Passerelle ESP32 : LoRa vers HTTPS, retour descendant |
| `backend/schema.sql` | Base froide SQLite (compatible PostGIS, voir 4.2) |
| `backend/main.py` | API FastAPI : GPS chauffeur, ETA, Open-Meteo, événements, LLM |
| `backend/driver.html` | Mini-application (PWA) du téléphone du chauffeur |
| `spatial/heatmap.py` | Heatmap IDW multi-abris (folium) |
| `simulateur/simulateur.py` | Terrain virtuel : capteurs (Open-Meteo), passerelle et bus simulés (section 4.5) |
| `backend/ecran.html` | « LED virtuelle » de l'abri, servie sur `/ecran` |

<div class="callout teal" markdown>
**Atelier de Lomé : des PC et Internet, pas de matériel.** Les sections sur le matériel (4.1 : ESP32, capteurs, LoRa, énergie solaire) restent la **référence** pour le jour où les abris seront équipés, mais elles ne sont **pas utilisées** pendant le mois. Les maillons matériels sont remplacés par `simulateur/simulateur.py` (section 4.5), qui envoie au backend **les mêmes trames JSON**, étiquetées `source = 'capteur_virtuel'`. Le backend, la base et l'analyse sont identiques.
</div>

<div class="callout amber" markdown>
**Trois hypothèses à dire franchement aux étudiants** (elles font partie de la leçon d'ingénierie) :

1. **API d'événements de Lomé.** Il n'existe pas, à notre connaissance, d'API publique standard et exhaustive des événements de Lomé. Le backend consomme donc un **contrat JSON** (section 2.3) que n'importe quelle source peut servir : Google Sheet publié, fichier JSON sur GitHub, API d'un organisateur. Collecter cette donnée locale est un vrai travail étudiant, pas un détail.
2. **LoRa 868 MHz.** Avant tout déploiement durable, vérifier auprès du régulateur togolais (ARCEP) le plan de fréquences autorisé ainsi que les limites de puissance et de duty-cycle. Pour la démo en salle, la puissance est faible et l'usage local.
3. **Seuils et coefficients.** Ils sont pédagogiques, inspirés des lignes directrices de l'OMS (2021) pour les PM2.5. Ce sont des valeurs à calibrer, pas une norme sanitaire.
</div>

# 1. Cadre théorique et pédagogique

## 1.1 Ancrage théorique

**Mark Weiser, l'informatique ubiquitaire (1991).** Dans *The Computer for the 21st Century*, Weiser défend que les technologies les plus profondes sont celles qui disparaissent : elles se fondent dans le quotidien jusqu'à devenir indiscernables. Ici, l'usager n'utilise pas un « système IoT ». Il attend son bus, voit une couleur, lit une phrase, et sa décision change : rester à l'ombre, mettre un masque, partir plus tôt.

> **Principe de conception : zéro apprentissage côté usager.** Une couleur, une phrase, une durée d'attente. Aucune application à installer pour l'usager de l'abri.

**Herbert A. Simon, les sciences de la conception (*The Sciences of the Artificial*, 1969).** Un artefact est une **interface** entre deux environnements :

- un **environnement interne** : sa substance et son organisation (ESP32, capteurs, LoRa, plante, logiciel) ;
- un **environnement externe** : le milieu où il opère (chaleur, poussière d'Harmattan, averses, usagers).

Concevoir, c'est faire en sorte que l'intérieur atteigne ses buts dans l'extérieur.

| Concept de Simon | Dans notre projet |
|---|---|
| Environnement interne | ESP32, SDS011, BME280, LoRa, LED, plante, base SQLite, API FastAPI, LLM |
| Environnement externe | Chaleur urbaine, PM2.5/PM10 (Harmattan, trafic, remise en suspension), averses tropicales, publics vulnérables |
| Interface (l'artefact) | L'abri bus : il capte à 1,5-2 m, affiche, rafraîchit, informe |
| Critère de satisfaction | L'usager décide mieux, plus tôt, avec moins d'exposition |

```mermaid
flowchart LR
  I["Environnement interne<br/>ESP32 · capteurs · LoRa<br/>logiciel · plante"]
  A(["Artefact<br/>Abri bus intelligent"])
  E["Environnement externe<br/>chaleur · poussière · pluie<br/>usagers vulnérables"]
  I <--> A <--> E
  classDef interne fill:#e7eef4,stroke:#2f6f9f,color:#0f2a3d
  classDef artefact fill:#163a52,stroke:#e8a33d,stroke-width:3px,color:#ffffff
  classDef externe fill:#fdf1dd,stroke:#e8a33d,color:#6b3d05
  class I interne
  class A artefact
  class E externe
```

**Conséquence pédagogique :** on évalue l'artefact sur son **effet dans l'environnement externe**, pas sur sa sophistication interne. Un projet étudiant réussi est un projet dont on peut mesurer l'effet sur le terrain.

## 1.2 Ancrage territorial : Lomé

Lomé est une ville littorale où l'on se déplace beaucoup en transport collectif et en deux-roues, et où l'on attend souvent à l'air libre.

- **Chaleur urbaine.** Les températures sont élevées toute l'année et la forte humidité aggrave la température ressentie. L'ombre et la végétation sont des leviers concrets.
- **Poussières et Harmattan.** En saison sèche (en général de novembre à mars), le vent chargé de poussières sahariennes dégrade la qualité de l'air : les PM10 et PM2.5 augmentent. L'exposition se joue à hauteur de respiration, d'où un capteur posé à 1,5-2 m.
- **Averses tropicales.** Elles désorganisent la circulation et allongent l'attente. Elles font aussi basculer les choix de sortie vers les lieux couverts.
- **Publics vulnérables.** Femmes enceintes, personnes asthmatiques, personnes âgées, enfants. Pour eux, la différence entre « vous pouvez attendre » et « évitez l'attente prolongée » a une valeur sanitaire directe.

<div class="callout navy" markdown>
**La rupture que le projet résout.** Aujourd'hui, on *observe* le territoire : stations lointaines, modèles régionaux, applications météo génériques. Mais l'information n'arrive pas **à l'endroit et au moment où la décision se prend** : l'arrêt de bus, à 1,5 m du sol, à 7h40. L'abri devient le point de jonction entre observation et protection.
</div>

## 1.3 Boucle chaude et boucle froide

| | <span class="tag hot">Boucle chaude</span> | <span class="tag cold">Boucle froide</span> |
|---|---|---|
| **Horizon** | Secondes à minutes | Jours à saisons |
| **Question** | Que dois-je faire maintenant ? | Que s'est-il passé, que va-t-il se passer ? |
| **Exemples** | LED rouge si PM2.5 élevées ; « bus dans 6 min » ; « partez à 17h42 » | Historique spatio-temporel ; coefficient de retard sous pluie ; effet d'un abri végétalisé ; heatmap multi-abris |
| **Où elle vit** | Nœud ESP32, passerelle, API temps réel | Base de données, scripts batch, cartes |
| **Modèle** | Règles à seuils, formules simples, LLM de verbalisation | Statistiques, interpolation IDW, comparaison appariée végétalisé/témoin |
| **Risque si absente** | L'usager n'est pas protégé | On ne sait pas si le dispositif sert à quelque chose |

Les deux boucles sont **couplées** : la boucle froide **calibre** la boucle chaude. Par exemple, le coefficient de retard sous pluie, calculé à partir de `trajets_historiques`, pondère l'ETA temps réel.

```mermaid
flowchart LR
  subgraph HOT["Boucle chaude · secondes à minutes"]
    direction LR
    S["Capteurs · GPS bus<br/>Open-Meteo"] --> R["Règles à seuils<br/>ETA · alerte pluie"] --> A["LED · message<br/>réponse LLM"]
  end
  subgraph COLD["Boucle froide · jours à saisons"]
    direction LR
    D[("Base spatio-temporelle")] --> M["IDW · coefficients de retard<br/>végétalisé vs témoin"] --> O["Heatmap · rapport<br/>recalibrage"]
  end
  S -- "historise" --> D
  M -- "calibre" --> R
  classDef hot fill:#fdf1dd,stroke:#e8a33d,color:#6b3d05
  classDef cold fill:#e7eef4,stroke:#2f6f9f,color:#0f2a3d
  class S,R,A hot
  class D,M,O cold
```

## 1.4 Tableau synthétique Pourquoi / Quoi / Où / Comment

| Question | Réponse appliquée à l'architecture globale |
|---|---|
| **Pourquoi** | Protéger concrètement des usagers exposés (chaleur, poussière, pluie), rendre le temps d'attente prévisible, et prouver par la donnée l'effet d'un mobilier végétalisé. |
| **Quoi** | Un abri bus hybride (capteurs + LED + végétal), un backend de fusion (capteurs locaux, Open-Meteo, GPS bus, événements), un assistant citoyen LLM et une carte de chaleur multi-abris. |
| **Où** | Capteurs à 1,5-2 m (hauteur de respiration) sous l'abri ; passerelle LoRa en hauteur, avec accès internet ; téléphone du chauffeur dans le bus ; serveur sur VPS ou mini-PC ; usager sur son smartphone. |
| **Comment** | ESP32 + SDS011 + BME280 + WS2812B + LoRa SX1276 ; HTTPS vers FastAPI ; SQLite (PostGIS à l'échelle) ; règles + IDW + coefficients ; LLM qui verbalise des faits calculés par le code. |

# 2. Deux cas d'usage interconnectés

## 2.1 Vue d'ensemble

```mermaid
flowchart LR
  subgraph TERRAIN["Terrain · abri bus"]
    direction TB
    CAP["Capteurs<br/>SDS011 · BME280"] --> ESP["ESP32 · nœud"]
    ESP --> LED["Bandeau LED<br/>WS2812B"]
    VEG["Plante · ombrage"]
  end
  GW["Passerelle LoRa<br/>ESP32 + SX1276"]
  PH["Téléphone chauffeur<br/>driver.html · GPS"]
  subgraph CLOUD["Serveur · FastAPI"]
    direction TB
    API["API REST<br/>main.py"]
    DB[("Base froide<br/>SQLite / PostGIS")]
    LLM["LLM<br/>verbalisation"]
    HM["Heatmap IDW<br/>heatmap.py"]
    API --> DB
    API --> LLM
    DB --> HM
  end
  OM["Open-Meteo<br/>météo + air"]
  EV["API événements<br/>Lomé"]
  USER["Usager<br/>PWA ou bot"]
  ESP -- "LoRa 868 MHz" --> GW
  GW -- "HTTPS POST" --> API
  API -. "downlink pluie" .-> GW
  PH -- "HTTPS 4G · GPS 5 s" --> API
  OM --> API
  EV --> API
  USER <--> API
  classDef terrain fill:#eaf6ef,stroke:#6fbf8e,color:#173d26
  classDef cloud fill:#e7eef4,stroke:#2f6f9f,color:#0f2a3d
  classDef ext fill:#163a52,stroke:#0f2a3d,color:#ffffff
  classDef radio fill:#fdf1dd,stroke:#e8a33d,stroke-width:2px,color:#6b3d05
  class CAP,ESP,LED,VEG terrain
  class API,DB,LLM,HM cloud
  class OM,EV,USER,PH ext
  class GW radio
```

<div class="callout amber" markdown>
**Règle d'or de l'architecture : le code calcule, le LLM verbalise.** L'heure de départ, l'ETA et le filtrage « lieux couverts » sont calculés de façon déterministe en Python. Le LLM ne reçoit que des faits vérifiés et en tire une réponse naturelle. Le système reste ainsi testable, et le LLM ne peut pas inventer d'horaires.
</div>

## 2.2 Cas 1 : l'Abri Bus Intelligent (terrain, microclimat, prévention)

<figure class="photo"><img src="../atelier/assets/abri_bus_intelligent.jpg" alt="L'abri bus intelligent à développer"><figcaption>Le mobilier urbain à développer (visuel d'intention, image générée, pas un abri existant). Toit solaire : <em>Énergie</em> · afficheur bus, air, température : <em>Action</em> · boîtiers à persiennes : <em>Capteur</em> · mur végétal : actionneur physique, à comparer à un abri témoin · borne : l'Assistant citoyen.</figcaption></figure>

### Mobilier hybride

- **Capteurs à 1,5-2 m**, sous un auvent ventilé mais à l'abri du soleil direct et de la pluie : abri de type Stevenson ou boîtier à persiennes, avec l'entrée d'air du SDS011 protégée des éclaboussures.
- **Actionneur physique végétalisé.** Un toit ou une paroi végétale (plantes locales résistantes à la chaleur) apporte ombre et évapotranspiration. En extension : une micro-irrigation goutte-à-goutte pilotée par un relais.
- **Actionneur informationnel.** Un bandeau WS2812B haute visibilité : la couleur indique la qualité de l'air, la pulsation le stress thermique, l'animation bleue la pluie annoncée.
- **Abri témoin.** Un abri non végétalisé, équipé des mêmes capteurs. Il est indispensable pour mesurer l'effet du végétal (plan d'expérience apparié).

### Fusion de données

1. **Capteurs locaux DIY** : PM2.5, PM10, température, humidité, pression.
2. **Open-Meteo** (API météo et API qualité de l'air) : contexte régional, prévision de pluie, indice UV, poussières modélisées.
3. **Règle de fusion.** La mesure locale prime pour l'affichage immédiat. Open-Meteo apporte l'anticipation (pluie dans l'heure) et sert de référence pour détecter une dérive du capteur.

**Temps d'attente réel.** Le smartphone du chauffeur envoie sa position GPS toutes les 5 secondes. Le backend calcule :

> **ETA = (distance × facteur_route) / vitesse_lissée × coefficient_pluie**

Le coefficient vient de la base froide (`trajets_historiques`). Tant que l'historique est trop mince, on utilise une valeur par défaut.

```mermaid
sequenceDiagram
  autonumber
  participant N as Nœud ESP32
  participant G as Passerelle LoRa
  participant S as Serveur FastAPI
  participant B as Téléphone chauffeur
  participant O as Open-Meteo
  participant U as Usager
  loop toutes les 10 min
    S->>O: météo + qualité de l'air
    O-->>S: JSON
    S->>S: stocke (source open-meteo)
  end
  loop toutes les 60 s
    N->>G: trame JSON (LoRa 868 MHz)
    G->>S: POST /telemetry (+ RSSI, SNR)
    S-->>G: downlink pluie
    G-->>N: alerte pluie (LoRa)
    N->>N: LED couleur, pulsation, point bleu
  end
  loop toutes les 5 s
    B->>S: POST /bus/position (GPS)
  end
  U->>S: GET /abris/ID/attente
  S->>S: ETA = distance x 1,3 / vitesse x k_pluie
  S-->>U: attente en minutes + message air
```

## 2.3 Cas 2 : l'Assistant Citoyen, « Qu'est-ce que je vais pouvoir faire aujourd'hui ? »

**Entrées croisées :** les événements de Lomé, les dernières mesures des abris, les prévisions Open-Meteo, la position GPS du bus et celle de l'usager.

**Pipeline, d'abord déterministe puis confié au LLM :**

1. Récupérer et normaliser les événements du jour, au format du contrat ci-dessous.
2. Calculer le contexte : pluie probable, PM2.5 locale, température ressentie.
3. Scorer les événements. Si la pluie est probable à 60 % ou plus, ou si les PM2.5 atteignent 35 µg/m³, on favorise les **lieux couverts** ; sinon, on favorise la **proximité**.
4. Calculer pour chaque candidat le temps de trajet ajusté (coefficient de pluie) et **l'heure de départ conseillée = début − trajet − attente estimée − marge**.
5. Envoyer ces faits au LLM avec une consigne stricte : une réponse courte, chaleureuse, actionnable, **sans inventer de chiffres**.

```mermaid
flowchart TD
  Q["Question + position GPS<br/>de l'usager"] --> C["Contexte<br/>pluie · PM2.5 · température ressentie"]
  EV["Événements du jour<br/>contrat JSON"] --> SC
  C --> SC["Scoring déterministe<br/>lieux couverts si pluie ou air dégradé"]
  BUS["Position du bus<br/>ETA pondéré par la pluie"] --> PL
  SC --> PL["Trajet total + heure de départ<br/>marche + attente + trajet + marge"]
  PL --> F{{"Faits vérifiés<br/>JSON"}}
  F --> LLM["LLM<br/>verbalise sans inventer"]
  LLM --> R(["Réponse : sorties adaptées<br/>et heure exacte de départ"])
  classDef calc fill:#e7eef4,stroke:#2f6f9f,color:#0f2a3d
  classDef facts fill:#fdf1dd,stroke:#e8a33d,stroke-width:2px,color:#6b3d05
  classDef llm fill:#163a52,stroke:#0f2a3d,color:#ffffff
  classDef out fill:#eaf6ef,stroke:#6fbf8e,stroke-width:2px,color:#173d26
  class Q,C,EV,SC,BUS,PL calc
  class F facts
  class LLM llm
  class R out
```

**Contrat JSON des événements.** N'importe quelle source peut le servir, à condition que la variable d'environnement `EVENTS_API_URL` pointe dessus. Un exemple se trouve dans `data/events_example.json`, et un générateur d'événements « du jour » dans `data/make_demo_events.py`.

```json
{
  "events": [
    {
      "id": "evt-001",
      "titre": "Titre de l'événement",
      "lieu": "Nom du lieu",
      "lat": 6.1319,
      "lon": 1.2228,
      "debut": "2026-12-04T19:30:00+00:00",
      "fin": "2026-12-04T22:00:00+00:00",
      "categorie": "concert|culture|maquis|sport|autre",
      "couvert": true,
      "prix": "gratuit|5000 FCFA",
      "url": "https://..."
    }
  ]
}
```

> **Tâche étudiante n°1 :** alimenter cette source avec de vraies données de Lomé : visites de lieux, pages d'organisateurs, partenariats avec des maquis et des centres culturels.

# 3. Matrice complète du système

| Axe | <span class="tag hot">Chaude</span> Abri Bus | <span class="tag hot">Chaude</span> Assistant Citoyen | <span class="tag cold">Froide</span> Gouvernance & Heatmap |
|---|---|---|---|
| **Énergie** | Panneau solaire 20 W + batterie LiFePO4 12,8 V (ou 3S 18650) + buck 5 V ; budget de l'ordre de 30-40 Wh/jour ; SDS011 en duty-cycle ; LED plafonnées en luminosité, réduites la nuit | Serveur sur VPS ou mini-PC/Raspberry Pi sur secteur avec onduleur ; consommation négligeable ; coût variable = appels LLM | Même serveur ; traitements batch (cron) hors heures de pointe |
| **Capteur / Entrée** | SDS011 (PM2.5/PM10), BME280 (T, HR, P), GPS du téléphone chauffeur | Question de l'usager + sa position ; API événements ; Open-Meteo ; dernières mesures des abris ; position du bus | Tables `mesures_environnement`, `positions_bus`, `trajets_historiques`, `abris_bus` |
| **Transmission** | LoRa 868 MHz (nœud → passerelle) ; HTTPS (passerelle → API) ; HTTPS 4G (téléphone) ; retour descendant LoRa (alerte pluie) | HTTPS REST (PWA, Telegram/WhatsApp en extension) ; appels sortants vers Open-Meteo, événements, LLM | Accès SQL local ; export HTML (carte), CSV, rapports |
| **Modèle** | Règles à seuils (PM2.5 par paliers, température ressentie de Steadman) ; ETA = distance × facteur / vitesse × k_pluie | Scoring déterministe des sorties + LLM de verbalisation (faits calculés fournis en entrée) | IDW ; coefficient de retard par classe de pluie ; comparaison appariée végétalisé/témoin |
| **Trigger** | Cycle de mesure de 60 s ; PM2.5 ou température ressentie franchissant un seuil ; pluie annoncée ; bus à moins de N minutes | Requête de l'usager ; option : envoi programmé à 6h30 | Cron horaire (Open-Meteo, agrégats) ; cron nocturne (coefficients) ; fin de période (analyse végétalisé/témoin) |
| **Action / Actionneur** | Bandeau LED (couleur, pulsation, animation pluie) ; affichage de l'attente ; plante (ombre, évapotranspiration) ; option : micro-irrigation | Réponse en langage naturel : idées de sorties adaptées, heure de départ, trajet ajusté | Carte de chaleur interactive ; rapport d'impact ; recalibrage des coefficients ; recommandations d'implantation |

## Seuils sanitaires du prototype (à calibrer)

| PM2.5 (µg/m³) | Couleur LED | Message pour l'usager |
|---|---|---|
| ≤ 15 | <span class="tag leaf">VERT</span> | Air bon |
| 15-35 | <span class="tag amber">JAUNE</span> | Modéré : personnes sensibles, limitez l'effort |
| 35-55 | <span class="tag hot">ORANGE</span> | Mauvais pour les sensibles : évitez l'attente prolongée |
| 55-150 | <span class="tag" style="background:#c92a2a">ROUGE</span> | Mauvais pour tous : masque conseillé, abri fermé ou lieu couvert |
| > 150 | <span class="tag" style="background:#7048e8">VIOLET</span> | Très mauvais : évitez de rester à l'extérieur |

**Température ressentie** (formule de Steadman simplifiée, sans vent) :
`AT = T + 0,33 × e − 4,0` avec `e = (HR/100) × 6,105 × exp(17,27 × T / (237,7 + T))`.
La LED pulse en orange à AT ≥ 32 °C et en rouge à AT ≥ 38 °C.

# 4. Dossier technique et code du prototype

## 4.1 Matériel et firmware ESP32 (Cas 1)

<div class="callout off-block" markdown>
<span class="absent">NON DISPONIBLE PENDANT L'ATELIER</span> Cette section décrit le matériel cible. Pendant le mois, il est remplacé par le terrain virtuel (section 4.5).
</div>

### 4.1.1 Liste de matériel (kit par binôme)

| Réf. | Composant | Qté | Remarque |
|---|---|---|---|
| A | ESP32 DevKit V1 (30 broches) | 2 | 1 nœud + 1 passerelle |
| B | Module LoRa SX1276 868 MHz (RFM95W ou Ra-02 868) + antenne 868 MHz | 2 | Toujours brancher l'antenne avant d'alimenter |
| C | SDS011 (ou PMS5003 en variante) | 1 | Ventilateur à durée de vie limitée, d'où le duty-cycle |
| D | BME280 (I2C, adresse 0x76 ou 0x77) | 1 | À éloigner de toute source de chaleur |
| E | Bandeau WS2812B 30 LED (5 V) | 1 | Luminosité plafonnée dans le code |
| F | Condensateur 1000 µF/10 V, résistance 330 Ω | 1 | Protection du bandeau |
| G | Convertisseur de niveau 74AHCT125 (recommandé) | 1 | 3,3 V vers 5 V sur la ligne data des LED |
| H | Alimentation : buck 5 V/3 A, batterie, panneau solaire 20 W + contrôleur | 1 | En salle : bloc USB 5 V/2 A |
| I | Boîtier à persiennes (abri type Stevenson DIY) | 1 | Capteurs hors soleil direct et hors pluie |

### 4.1.2 Schéma de câblage

```mermaid
flowchart LR
  PWR["Alimentation 5 V<br/>buck ou USB · GND commun"]
  ESP["ESP32 DevKit V1"]
  BME["BME280<br/>I2C 0x76"]
  SDS["SDS011<br/>UART"]
  LORA["SX1276 868 MHz<br/>SPI"]
  SHIFT["74AHCT125<br/>+ résistance 330 Ω"]
  LEDS["Bandeau WS2812B<br/>30 LED + 1000 µF"]
  PWR -- "5 V vers VIN" --> ESP
  PWR -- "5 V" --> SDS
  PWR -- "5 V" --> LEDS
  ESP -. "3V3" .-> BME
  ESP -. "3V3 seulement" .-> LORA
  ESP <-->|"I2C : SDA 21 · SCL 22"| BME
  SDS -->|"TX vers GPIO16"| ESP
  ESP -->|"GPIO17 vers RX"| SDS
  ESP <-->|"SPI : SCK 18 · MISO 19 · MOSI 23<br/>NSS 5 · RST 14 · DIO0 26"| LORA
  ESP -->|"GPIO4 (3,3 V)"| SHIFT
  SHIFT -->|"DIN (5 V)"| LEDS
  classDef power fill:#fdf1dd,stroke:#e8a33d,color:#6b3d05
  classDef mcu fill:#163a52,stroke:#0f2a3d,stroke-width:2px,color:#ffffff
  classDef mod fill:#eaf6ef,stroke:#6fbf8e,color:#173d26
  class PWR power
  class ESP mcu
  class BME,SDS,LORA,SHIFT,LEDS mod
```

| Module | Signal | Broche ESP32 | Remarque |
|---|---|---|---|
| BME280 | SDA / SCL | GPIO21 / GPIO22 | Alim 3V3 ; adresse 0x76 ou 0x77 |
| SDS011 | TX → RX2 | GPIO16 | Alim 5 V ; la logique 3,3 V de l'ESP32 est acceptée |
| SDS011 | RX ← TX2 | GPIO17 | |
| SX1276 | SCK / MISO / MOSI | GPIO18 / 19 / 23 | Alim 3V3 uniquement, jamais 5 V |
| SX1276 | NSS / RST / DIO0 | GPIO5 / 14 / 26 | Antenne 868 MHz branchée avant toute émission |
| WS2812B | DIN | GPIO4 | Via 74AHCT125 puis 330 Ω ; 1000 µF entre 5 V et GND au bandeau |
| Alimentation | 5 V | VIN | GND commun obligatoire entre tous les modules |

> **À faire verbaliser par les étudiants :** GND commun ; antenne branchée avant émission ; pas de 5 V sur le SX1276 ; capteurs à l'ombre et ventilés, sinon la température mesurée est celle du boîtier et non celle de l'air.

### 4.1.3 Firmware du nœud : `firmware/node_abri/node_abri.ino`

**Prérequis Arduino IDE :** la carte *ESP32 by Espressif* et les bibliothèques LoRa (Sandeep Mistry), Adafruit BME280 (+ Adafruit Unified Sensor), Adafruit NeoPixel et ArduinoJson (v7).

**Logique.** Une machine à deux états (`SLEEPING` / `WARMING`) cadencée par `millis()`, sans `delay()` bloquant, pour que l'animation des LED reste fluide.
- Le ventilateur du SDS011 ne tourne que 30 s par minute, ce qui préserve sa durée de vie et économise l'énergie.
- Après chaque émission, le nœud écoute pendant 4 s un éventuel message descendant : l'alerte pluie, calculée par le serveur avec Open-Meteo.

Le listing complet est en annexe A.

> **Budget radio :** une trame JSON d'environ 110 octets en SF9/125 kHz dure de l'ordre de 0,4 s. À une émission par minute, le duty-cycle reste sous 1 %.

### 4.1.4 Firmware de la passerelle : `firmware/gateway_lora/gateway_lora.ino`

La passerelle écoute le LoRa et enrichit chaque trame (RSSI, SNR). Elle la poste ensuite en HTTPS au backend, puis renvoie en LoRa le champ `downlink` de la réponse (par exemple une alerte pluie).
*Variante MQTT :* remplacer `forward()` par un `publish` PubSubClient vers `abri/<id>/telemetry`. Listing en annexe B.

### 4.1.5 Check-list de validation matérielle (à faire en direct)

<div class="checklist" markdown>

- Moniteur série du nœud : `Noeud pret`, puis une trame JSON par minute.
- Souffler doucement près du SDS011 : `pm25` monte et la LED passe du vert au jaune ou à l'orange.
- Poser un doigt près du BME280 : `t` et `h` varient.
- Moniteur de la passerelle : `[HTTP] 200` après chaque trame.
- Déclencher une alerte pluie côté serveur : `[LoRa] downlink envoye`, puis le point bleu court sur le bandeau.

</div>

## 4.2 Base de données froide : `backend/schema.sql`

**Principes du modèle :**
- Horodatages en ISO 8601 UTC. Lomé est à UTC+0, ce qui évite les pièges de fuseau.
- Une seule table de mesures, avec une colonne `source` (capteur local ou Open-Meteo) pour pouvoir comparer les deux.
- `classe_pluie` est une **colonne générée** : la base la calcule, elle est donc cohérente partout.
- Les statistiques dérivées sont des **vues**, pas des tables dupliquées.

```mermaid
erDiagram
  abris_bus ||--o{ mesures_environnement : "mesure"
  abris_bus ||--o{ trajets_historiques : "départ"
  abris_bus ||--o{ trajets_historiques : "arrivée"
  abris_bus {
    text id PK
    text nom
    real latitude
    real longitude
    text statut "vegetalise ou temoin"
    real hauteur_capteur_m
    text ligne_principale
  }
  mesures_environnement {
    int id PK
    text abri_id FK "NULL si Open-Meteo"
    text horodatage
    text source "capteur_local ou open-meteo"
    real pm25
    real pm10
    real temperature_c
    real humidite_pct
    real precipitation_mm
  }
  positions_bus {
    int id PK
    text bus_id
    text ligne
    text horodatage
    real latitude
    real longitude
    real vitesse_kmh
    real cap_deg
  }
  trajets_historiques {
    int id PK
    text bus_id
    text abri_depart_id FK
    text abri_arrivee_id FK
    int duree_sec
    real distance_m
    real precip_mm_h
    text classe_pluie "colonne générée"
  }
  evenements {
    text id PK
    text titre
    text lieu
    text debut
    int couvert
  }
```

Le schéma complet est en annexe C. **Requêtes à montrer en direct** (`backend/queries_demo.sql`) :

```sql
-- Le végétal rafraîchit-il ? (moyenne des écarts horaires)
SELECT COUNT(*) AS heures_comparees,
       ROUND(AVG(delta_temp_c), 2) AS delta_t_moyen,
       ROUND(AVG(delta_pm25), 2)   AS delta_pm25_moyen
FROM v_effet_vegetal;

-- De combien la pluie ralentit-elle le bus ?
SELECT * FROM v_coeff_pluie ORDER BY coeff_retard;
```

**Variante PostGIS** (pour le passage à l'échelle, voir `backend/postgis_migration.sql`) :
1. Convertir l'horodatage `TEXT` en `timestamptz`.
2. Remplacer `AUTOINCREMENT` par `GENERATED ALWAYS AS IDENTITY`.
3. Ajouter la géométrie :

```sql
CREATE EXTENSION IF NOT EXISTS postgis;
ALTER TABLE abris_bus ADD COLUMN geom geography(Point, 4326);
UPDATE abris_bus SET geom = ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)::geography;
CREATE INDEX idx_abris_geom ON abris_bus USING GIST (geom);
```

## 4.3 Backend Python complet (Cas 1 + Cas 2 + LLM)

### 4.3.1 Installation et configuration

```bash
cd backend
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # puis éditer les valeurs
set -a && . ./.env && set +a
uvicorn main:app --host 0.0.0.0 --port 8000
```

| Variable | Rôle |
|---|---|
| `API_KEY` | Clé partagée avec la passerelle et le téléphone du chauffeur |
| `ANTHROPIC_API_KEY` | Clé du LLM (Cas 2) |
| `LLM_MODEL` | Modèle utilisé pour la réponse citoyenne |
| `EVENTS_API_URL` | URL du contrat JSON des événements (section 2.3) |
| `DB_PATH` | Chemin de la base SQLite (par défaut `lome.db`) |

La documentation interactive est générée automatiquement sur `http://localhost:8000/docs`, un excellent support de démo. Il faut exposer le serveur en **HTTPS**, car le navigateur du téléphone l'exige pour la géolocalisation : Caddy sur un VPS, ou un tunnel Cloudflare / ngrok pour la démo en salle.

### 4.3.2 Application du chauffeur : `backend/driver.html`

Une page légère (PWA minimale). Le chauffeur l'ouvre, saisit l'identifiant de son bus et appuie sur **Démarrer** : le navigateur envoie alors la position toutes les 5 s.
*Alternative sans code :* l'application Traccar Client configurée sur l'URL `/api/v1/bus/osmand`, endpoint fourni dans `main.py`.

### 4.3.3 Serveur : `backend/main.py`

**À parcourir dans l'ordre avec les étudiants :**
1. Configuration.
2. Outils : temps, base de données, géométrie.
3. Open-Meteo réel (météo et qualité de l'air), ingéré périodiquement dans la base froide.
4. Événements (contrat JSON).
5. Application FastAPI, sécurité et modèles de données.
6. Cas 1 : télémétrie des abris, GPS du chauffeur, ETA pondéré par la pluie.
7. Cas 2 : assistant citoyen, calcul déterministe puis LLM.

Listing complet en annexe D.

### 4.3.4 Scénario de démonstration en direct : `backend/demo.sh`

```bash
# 0. Démarrer le serveur (terminal 1)
uvicorn main:app --port 8000

# 1. Santé + météo réelle ingérée (Open-Meteo)
curl -s localhost:8000/api/v1/health
curl -s -X POST localhost:8000/api/v1/ingest/open-meteo -H "X-API-Key: CHANGEZ-MOI"

# 2. Simuler une trame de l'abri (comme la passerelle LoRa le ferait)
curl -s -X POST localhost:8000/api/v1/telemetry \
  -H "Content-Type: application/json" -H "X-API-Key: CHANGEZ-MOI" \
  -d '{"id":"ABRI-01","seq":1,"pm25":42.5,"pm10":80.1,"pm_ok":true,
       "t":33.4,"h":62,"p":1009.8,"at":38.1,"led":"ORANGE"}'

# 3. Position du bus à ~1 km de l'abri, se dirigeant vers lui
curl -s -X POST localhost:8000/api/v1/bus/position \
  -H "Content-Type: application/json" -H "X-API-Key: CHANGEZ-MOI" \
  -d '{"bus_id":"BUS-12","ligne":"L1","latitude":6.1635,
       "longitude":1.2135,"vitesse_kmh":15,"cap_deg":0}'

# 4. Temps d'attente réel pondéré par la pluie
curl -s localhost:8000/api/v1/abris/ABRI-01/attente

# 5. Cas 2 : l'assistant citoyen (usager au centre-ville)
curl -s -X POST localhost:8000/api/v1/assistant -H "Content-Type: application/json" \
  -d '{"latitude":6.1319,"longitude":1.2228,"profil":"femme enceinte"}'

# 6. Sans matériel, en continu : capteurs virtuels, bus virtuels, passerelle (section 4.5)
python ../simulateur/simulateur.py --bus 3 --pm25 45   # puis /ecran?abri=ABRI-01
```

> **Limites connues** (à discuter, c'est de l'ingénierie honnête) :
> - L'ETA utilise une distance à vol d'oiseau majorée, sans réseau routier.
> - Le sens de marche repose sur le cap du téléphone.
> - SQLite convient jusqu'à quelques abris ; au-delà, passer à PostGIS.
> - La clé API unique est un compromis de démo. En production : une clé par appareil et HTTPS strict.

## 4.4 Démonstrateur Spatial Intelligence : heatmap multi-abris (`spatial/heatmap.py`)

**Objectif pédagogique :** passer de **points de mesure** (15 à 20 abris) à un **champ continu** sur la ville grâce à l'interpolation IDW (*Inverse Distance Weighting*). La valeur en un point est la moyenne des valeurs des abris, pondérée par 1 / distance^p (ici p = 2). Le script produit une carte HTML interactive à trois couches :
- température ;
- PM2.5 ;
- écart à la moyenne des abris témoins, qui fait apparaître l'îlot de fraîcheur des abris végétalisés.

<figure markdown>
<img src="../atelier/assets/idw_principe.svg" alt="Principe de l'interpolation IDW" style="max-height:80mm">
</figure>

**Honnêteté sur les données.** Le jeu de données est **simulé**, avec une graine fixe (donc reproductible) et des hypothèses explicites :
- un centre dense plus chaud ;
- un gradient de poussière ;
- un effet végétal de −1,4 à −3,0 °C et de −8 à −20 % de PM2.5.

Il illustre la méthode mais ne prouve rien : la preuve viendra de la collecte réelle des étudiants. Avec l'option `--db`, le même script lit les vraies mesures de la base froide.

```bash
pip install -r spatial/requirements.txt
python spatial/heatmap.py --n 18             # données simulées
python spatial/heatmap.py --db backend/lome.db  # données réelles
```

**Lecture guidée en direct (3 questions aux étudiants) :**

1. Dans la couche *Écart à la moyenne des témoins*, où sont les poches bleues ? *(Autour des abris végétalisés.)*
2. Que se passe-t-il si l'on passe `--power` de 2 à 4 ? *(Les poches deviennent plus locales : c'est le paramètre de « portée » de chaque capteur.)*
3. Pourquoi 18 points ne suffisent-ils pas à conclure ? *(Variabilité, emplacement, heure, absence d'appariement : lien direct avec `v_effet_vegetal`.)*

## 4.5 Terrain virtuel : l'atelier sans matériel (`simulateur/simulateur.py`)

**Le besoin.** Les étudiants n'ont que des ordinateurs et Internet. On garde la boucle entière, et on remplace chaque maillon matériel par un jumeau logiciel qui produit les **mêmes données**, au **même format**, à la **même fréquence** :

| Maillon | Matériel (section 4.1) | Jumeau dans `simulateur.py` |
|---|---|---|
| Énergie | <span class="off">solaire 20 W + LiFePO4</span> | PC sur secteur ; **tampon** `simulateur/tampon.jsonl` qui garde les trames pendant une coupure et les renvoie au retour |
| Capteur air/chaleur | <span class="off">SDS011, BME280</span> | Open-Meteo (`current`, `past_days` ≤ 92) aux coordonnées de chaque abri, cache 10 min, + effets locaux simulés (bus à moins de 60 m, heure de pointe, toit végétal) |
| Capteur bus | <span class="off">téléphone du chauffeur</span> | bus virtuels sur le tracé de la ligne L1, 18 km/h, ralentis aux heures de pointe et par la pluie, position POSTée toutes les 5 s |
| Transmission | <span class="off">LoRa 868 → passerelle</span> | `POST /api/v1/telemetry` et `/api/v1/bus/position`, même JSON, même `X-API-Key` |
| Action | <span class="off">bandeau WS2812B</span> | `backend/ecran.html` servi sur `/ecran?abri=ABRI-01` |

**La vérité cachée.** Le simulateur injecte des effets connus (constantes `VERITE` en haut du fichier) : −1,8 °C à 14h sous l'abri végétalisé, et des coefficients de retard par intensité de pluie. La boucle froide (`v_effet_vegetal`, `v_coeff_pluie`) doit les **retrouver** : c'est un test de la chaîne, pas un résultat sur le monde réel.

```bash
python simulateur/simulateur.py --bus 3               # temps réel
python simulateur/simulateur.py --pm25 45             # « souffler sur le capteur »
python simulateur/simulateur.py --plus-chaud 8        # « doigt sur le BME280 »
python simulateur/simulateur.py --pluie 8 --pannes 0.05
python simulateur/simulateur.py --historique 30 --graine 42   # 30 jours rejoués
python simulateur/simulateur.py --hors-ligne          # sans Internet (météo synthétique)
```

> **Limites à dire :** Open-Meteo est un modèle (maille de l'ordre de 10 km pour la météo, ≈ 40 km pour la qualité de l'air CAMS) : tous les abris voisins reçoivent la même valeur de fond, et les différences entre abris viennent des hypothèses du simulateur. Le tracé de la ligne L1 est approximatif.

Listing complet en annexe G.

# 5. Séance de lancement et feuille de route étudiante

<div class="callout leaf" markdown>
Cette section reprend la **séance de démonstration intégrale** du document d'origine. L'atelier de 2 heures orienté méthode, centré sur « comment mener un projet en un mois », est décrit dans `atelier/Guide_Animateur.md`, avec sa présentation et le guide étudiant des livrables.
</div>

## 5.1 Préparation (J−7 à J−1, instructeur)

<div class="checklist" markdown>

- Serveur en ligne en HTTPS (VPS ou tunnel), avec `API_KEY` et `ANTHROPIC_API_KEY` configurées, et `EVENTS_API_URL` pointant vers au moins quelques événements réels du jour.
- Nœud et passerelle flashés et testés ensemble, plus un second kit en secours.
- Dépôt Git cloné ; `requirements.txt` installé dans un venv testé sur une machine « vierge ».
- Réseau : Wi-Fi de la salle testé, partage 4G en secours.
- Filet de sécurité : une capture vidéo de la démo complète, enregistrée la veille. Une démo en direct peut échouer pour des raisons de réseau, pas de conception.
- Un téléphone avec `driver.html` ouvert et la permission de géolocalisation accordée.

</div>

## 5.2 Chronogramme de la démo intégrale

| Horaire | Bloc | Contenu et geste de l'instructeur | Trace |
|---|---|---|---|
| 0:00-0:10 | Pourquoi / Où | Accroche : « Vous attendez le bus à 7h40, il y a de la poussière et 36 °C ressentis. Que sait l'abri ? » Weiser, Simon ; le territoire. | Question de cadrage au tableau |
| 0:10-0:20 | Quoi / Comment | Boucle chaude et boucle froide (1.3) ; tableau 1.4. Le code calcule, le LLM verbalise. | Schéma des 2 boucles |
| 0:20-0:30 | Plans | Architecture (2.1), matrice (3), câblage (4.1.2). Faire nommer l'énergie, le capteur et la transmission d'un cas. | Matrice vue, câblage montré |
| 0:30-0:40 | Matériel live | Moniteur série ; souffler sur le SDS011, la LED change ; chauffer le BME280 ; montrer le point bleu de pluie. | LED verte puis jaune/orange |
| 0:40-0:50 | Base et serveur | `schema.sql` ; uvicorn ; `/docs` ; `ingest/open-meteo` : la météo réelle entre dans la base. | `SELECT * FROM mesures_environnement` |
| 0:50-1:00 | Cas 1 live | Trame de l'abri → base ; position du bus ; `GET /attente` ; expliquer `coeff_retard`. | Réponse JSON d'ETA |
| 1:00-1:07 | Cas 2 live | `POST /assistant` avec le profil « femme enceinte » ; lire la réponse, puis le JSON `faits`. | Réponse + faits |
| 1:07-1:15 | Heatmap live | `python heatmap.py`, ouvrir la carte, 3 questions de lecture guidée. | Carte ouverte |
| 1:15-1:30 | Prise en main | Binômes : cloner, lancer le serveur, passer le seuil PM2.5 orange à 40, relancer ; `heatmap.py --n 15`. | Capture d'écran |
| 1:30-1:50 | Cadrage projet | Chaque équipe remplit le canevas (5.3). Question de Simon : « quel est ton environnement externe ? » | Canevas rempli (photo) |
| 1:50-2:00 | Restitution flash | 1 minute par équipe : sujet, lieu, mesure, décision à changer. Rappel des livrables S1. | Liste des sujets validés |

## 5.3 Canevas vierge de transposition (à remplir par chaque équipe)

| Rubrique | Question guide |
|---|---|
| **Pourquoi** | Quelle décision d'un usager voulez-vous améliorer ? Quel risque ou quelle perte évite-t-on ? |
| **Usager cible** | Qui exactement (profil, moment de la journée, vulnérabilité) ? |
| **Environnement externe** | Quelles conditions du terrain l'artefact doit-il affronter (chaleur, poussière, pluie, foule, coupures) ? |
| **Quoi** | Que mesure-t-on ou que détecte-t-on ? Quelle grandeur, quelle unité ? |
| **Où** | Lieu précis (GPS), hauteur de pose, protection du capteur, accès à l'énergie et au réseau. |
| **Interface qui s'efface** | Comment l'usager reçoit-il l'information sans rien apprendre (couleur, son, phrase) ? |
| **Boucle chaude : déclencheur** | Quel seuil ou quel événement déclenche l'action ? |
| **Boucle chaude : action** | Quel actionneur ou quel message ? Quel délai acceptable ? |
| **Boucle froide : historisation** | Quelles tables, quelle fréquence, quelle durée de conservation ? |
| **Boucle froide : question d'analyse** | Quelle question la donnée accumulée permettra-t-elle de trancher ? |
| **Capteurs / entrées** | Références, interface (I2C, UART, API), coût, fiabilité connue. |
| **Sources externes** | API ou jeux de données ? Licence, limites, fréquence de mise à jour. |
| **Énergie** | Budget en Wh/jour, source, autonomie visée. |
| **Transmission** | LoRa, Wi-Fi, 4G, carte SD (hors ligne) ? Pourquoi ce choix ? |
| **Modèle** | Règles, formule, interpolation, LLM ? Qu'est-ce qui est calculé, qu'est-ce qui est verbalisé ? |
| **Plan d'expérience** | Quel point témoin ? Combien de jours ? Quel critère de réussite chiffré ? |
| **Éthique et données** | Positions de personnes ? Consentement, minimisation, anonymisation ? |
| **Risques** | Panne, vol, dérive capteur, fausse alerte : quel plan B ? |
| **Indicateur de succès** | Comment saura-t-on, dans un mois, que l'artefact sert à quelque chose ? |

## 5.4 Feuille de route sur 4 semaines (S1 à S4)

<figure markdown>
<img src="../atelier/assets/mois_4_sprints.svg" alt="Un mois, quatre sprints, quatre jalons">
</figure>

| Semaine | Thème | Activités | Jalon (critère de passage) | Livrables |
|---|---|---|---|---|
| **S1** | Cadrage et prototype bout en bout | Valider le sujet ; finaliser le canevas ; reproduire le patron (nœud + serveur) ; premier cycle complet capteur → base → réponse ; choisir le lieu terrain et relever ses coordonnées GPS. | **J1 :** une mesure réelle de l'équipe est visible dans sa base | Canevas validé, dépôt Git d'équipe, capture « bout en bout » |
| **S2** | Adaptation et fiabilisation | Adapter capteurs, seuils et schéma SQL au sujet ; boîtier protégé (pluie, soleil) ; autonomie énergétique ; journalisation et reprise après coupure ; première API externe. | **J2 :** 48 h de fonctionnement continu sans intervention | Mesure de consommation (Wh/jour), journal des pannes, schéma de base adapté |
| **S3** | Collecte réelle et boucle froide | Déployer sur site avec point témoin ; collecter au moins 5 jours consécutifs ; comparer avec Open-Meteo ; calibrer (co-localisation de deux capteurs) ; cartes et statistiques ; contrôle qualité. | **J3 :** jeu de données réel de plus de 5 jours, avec une analyse qui répond à la question | Jeu de données, notebook ou script d'analyse, carte ou graphique, note de limites |
| **S4** | Validation terrain et soutenance | Test avec de vrais usagers (5 à 10 retours) ; corriger les défauts majeurs ; répéter la soutenance ; geler le code. | **J4 :** démo répétée et reproductible | Dépôt final documenté (README), vidéo de secours, support de soutenance |

**Soutenance finale (15 min + 5 min de questions)** :
- Pourquoi et territoire : 2 min.
- Démo live des deux boucles : 6 min.
- Résultats de la boucle froide et limites : 4 min.
- Retours usagers et suite : 3 min.

| Critère d'évaluation (100 points) | Points |
|---|---|
| Pertinence territoriale et clarté du problème (Pourquoi / Où) | 20 |
| Fonctionnement bout en bout des deux boucles | 25 |
| Qualité et honnêteté des données réelles (témoin, calibration, limites) | 20 |
| Analyse de la boucle froide et conclusions justifiées | 20 |
| Qualité du code, du dépôt et de la documentation ; communication | 15 |

## 5.5 Règles de bonne conduite terrain (à rappeler en fin de séance)

- **Sécurité électrique.** Batteries au lithium avec protection, boîtiers étanches (IP65 recommandé), câbles fixés. Jamais d'installation sur du mobilier public sans l'accord de son propriétaire.
- **Données personnelles.** La position d'un chauffeur est une donnée personnelle : obtenir son accord, ne conserver que ce qui sert, ne pas la publier en clair.
- **Honnêteté sanitaire.** Présenter les seuils comme des indications de prototype, pas comme un avis médical. Ne jamais affirmer qu'un air est « sans danger » sur la seule foi d'un capteur low-cost non calibré.
- **Reproductibilité.** Tout résultat doit pouvoir être régénéré à partir de la base et du code du dépôt.

# Annexes : code source complet

Les fichiers ci-dessous sont **la version de référence du dépôt** : le PDF est régénéré à partir d'eux, il ne peut donc pas diverger du code.

## Annexe A : `firmware/node_abri/node_abri.ino`

<!-- listing: firmware/node_abri/node_abri.ino cpp -->

## Annexe B : `firmware/gateway_lora/gateway_lora.ino`

<!-- listing: firmware/gateway_lora/gateway_lora.ino cpp -->

## Annexe C : `backend/schema.sql`

<!-- listing: backend/schema.sql -->

## Annexe D : `backend/main.py`

<!-- listing: backend/main.py -->

## Annexe E : `backend/driver.html`

<!-- listing: backend/driver.html -->

## Annexe F : `spatial/heatmap.py`

<!-- listing: spatial/heatmap.py -->

## Annexe G : `simulateur/simulateur.py`

<!-- listing: simulateur/simulateur.py -->
