<!-- slide: dark cover -->
<div class="kicker">Atelier 2 heures · Bootcamp de Lomé</div>

# Un projet terrain en 1 mois

## De l'idée au capteur qui change une décision, avec la méthode « Penser l'Espace, Déployer le Réel »

<img src="../assets/boucle_abri.svg" style="max-height:78mm;margin-top:6mm">

Fil rouge : **l'Abri Bus Intelligent** et **l'Assistant Citoyen**

---

## Le contrat de ces deux heures

<img src="../assets/atelier_2h.svg" style="width:100%;max-height:none">

<div class="grid3 top small" markdown>
<div markdown>
**Vous repartez avec**

- une méthode en 6 maillons et 2 boucles
- un patron qui marche déjà
</div>
<div markdown>
**Vous aurez fait**

- votre canevas d'équipe rempli
- votre sujet validé en 1 minute chrono
</div>
<div markdown>
**Vous saurez**

- quoi livrer chaque semaine
- comment prouver que « ça marche »
</div>
</div>

---

<!-- slide: dark center -->
<div class="kicker">Accroche</div>

# 7h40. Arrêt de bus. 36 °C ressentis.

### L'Harmattan soulève la poussière. Une femme enceinte attend, sans savoir si le bus arrive dans 3 ou dans 25 minutes.

<p class="big" style="color:#e8a33d;margin-top:10mm">Que sait l'abri ?</p>

Rien. Aujourd'hui, l'information existe (stations, modèles, GPS)…
mais **elle n'arrive pas là où la décision se prend.**

---

## Notre ambition : faire arriver l'information là où l'on décide

<div class="grid2" markdown>
<div markdown>
<img src="../assets/livre/abri-bus.svg" style="max-height:100mm">
</div>
<div markdown>
**Le même abri, augmenté :**

- 🟢🟡🟠 une **couleur** dit la qualité de l'air
- 💓 une **pulsation** signale le stress thermique
- 🔵 un **point bleu** qui court annonce la pluie
- ⏱️ « **bus dans 6 min** », pluie comprise
- 🌿 un **toit végétal** qui rafraîchit… et qu'on **prouve** par la donnée
</div>
</div>

<div class="case" markdown>**Le principe de Weiser :** la meilleure technologie disparaît. L'usager n'installe rien, il **voit**, **comprend**, **décide**.</div>

---

<!-- slide: dark section -->
<div class="num">1</div>

# La méthode

Trois cultures, une boucle, deux temporalités, cinq questions

---

## Trois cultures dans la même pièce

<div class="grid2" markdown>
<div markdown>
<img src="../assets/livre/trois-cultures.svg" style="max-height:98mm">
</div>
<div markdown>
- **Design Thinking** : partir de l'humain *situé* (qui, où, quand, quelle décision ?)
- **Ingénierie système** : respecter les flux et les contraintes physiques (énergie, radio, poussière)
- **Prototypage frugal** : livrer vite, sans dépendance lourde au cloud

<div class="callout amber" markdown>Un projet terrain réussi, c'est **les trois à la fois** : il touche quelqu'un, il tient dehors, et il existe *cette semaine*.</div>
</div>
</div>

---

## Simon : l'artefact est une interface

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

<div class="case" markdown>**Conséquence :** on juge l'abri sur son **effet dehors** (l'usager décide mieux, plus tôt, moins exposé), **pas** sur la sophistication de son code. La question à poser à chaque équipe : *« quel est ton environnement externe ? »*</div>

---

## La boucle terrain : 6 maillons, pas un de moins

<img src="../assets/livre/boucle-terrain.svg" style="max-height:72mm">

<div class="chain" markdown>
<div><b>Énergie</b>de quoi vit-il ?</div>
<div><b>Capteur</b>que mesure-t-on ?</div>
<div><b>Transmission</b>comment ça voyage ?</div>
<div><b>Modèle</b>que calcule-t-on ?</div>
<div><b>Trigger</b>quand agit-on ?</div>
<div><b>Action</b>que change-t-on ?</div>
</div>

<p class="small">Un maillon oublié = un système qui ne tient pas dehors. C'est votre <strong>check-list universelle</strong>.</p>

---

## La boucle, maillon par maillon, sur nos deux cas

| Maillon | Cas 1 : Abri Bus | Cas 2 : Assistant Citoyen |
|---|---|---|
| **Énergie** | Solaire 20 W + LiFePO4, 30-40 Wh/jour, duty-cycle SDS011 | Serveur sur secteur ; coût = appels LLM |
| **Capteur** | SDS011 (PM2.5), BME280 (T, HR), GPS chauffeur | Question + position de l'usager, événements, Open-Meteo |
| **Transmission** | LoRa 868 MHz → passerelle → HTTPS | HTTPS REST (PWA, bot) |
| **Modèle** | Seuils OMS, T° ressentie, ETA × k_pluie | Scoring déterministe + LLM qui verbalise |
| **Trigger** | Cycle 60 s, seuil franchi, pluie annoncée | Requête de l'usager (ou 6h30) |
| **Action** | LED, minutes d'attente, ombre végétale | « Partez à 17h42, privilégiez le lieu couvert » |

<div class="case" markdown>**Même ossature, deux produits différents.** C'est exactement ce que vous allez faire : **transposer** l'ossature à *votre* terrain.</div>

---

## Deux temporalités : la boucle chaude et la boucle froide

<div class="grid2" markdown>
<div markdown>
<img src="../assets/livre/double-boucle.svg" style="max-height:92mm">
</div>
<div markdown>
<span class="tag hot">CHAUDE</span> **secondes → minutes**
*« Que dois-je faire maintenant ? »*
LED rouge · « bus dans 6 min » · alerte pluie

<span class="tag cold">FROIDE</span> **jours → saisons**
*« Que s'est-il passé ? Que faut-il changer ? »*
historique · heatmap · effet du végétal · politique publique

<div class="callout navy" markdown>**La froide calibre la chaude.** Le coefficient de retard sous pluie, appris de l'historique, corrige l'ETA en temps réel.</div>
</div>
</div>

---

## Les deux boucles dans notre système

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

<div class="case" markdown>**Sans chaude**, l'usager n'est pas protégé. **Sans froide**, personne ne sait si l'abri sert à quelque chose, et aucun élu ne financera le suivant.</div>

---

## Les 5 questions avant toute ligne de code

<div class="grid2" markdown>
<div markdown>
<img src="../assets/livre/cinq-questions.svg" style="max-height:98mm">
</div>
<div markdown>
| | Sur l'abri bus |
|---|---|
| **Pourquoi** | Protéger des usagers exposés, rendre l'attente prévisible |
| **Quoi** | PM2.5, T° ressentie, position du bus |
| **Où** | Sous l'abri, à **1,5-2 m** (hauteur de respiration), à l'ombre |
| **Quand** | Toutes les 60 s ; pic 7h-9h ; Harmattan nov.-mars |
| **Comment** | ESP32 + LoRa + FastAPI + SQLite |
</div>
</div>

<div class="case" markdown>**Le « Où » est une donnée, pas un décor.** Un capteur au soleil mesure… son boîtier. Un capteur à 3 m de haut ne mesure pas ce que respire l'usager.</div>

---

## La matrice des métiers : une même grille pour trois profils

<div class="grid2" markdown>
<div markdown>
<img src="../assets/livre/matrice-metiers.svg" style="max-height:96mm">
</div>
<div markdown>
| | Ce qu'il apporte à l'abri |
|---|---|
| ⚡ **Électronique** | câblage, 74AHCT125, budget énergie, boîtier ventilé |
| 💻 **Software** | firmware, API FastAPI, schéma SQL, tests |
| 🎨 **Design** | lisibilité des couleurs, emplacement, acceptabilité, message |

<p class="small">Dans chaque équipe : <strong>un référent par colonne</strong>, et tout le monde lit la même boucle.</p>
</div>
</div>

---

## Règle d'or : le code calcule, le LLM verbalise

```mermaid
flowchart LR
  Q["Question + position<br/>de l'usager"] --> C["Contexte<br/>pluie · PM2.5 · T° ressentie"]
  EV["Événements<br/>du jour"] --> SC
  C --> SC["Scoring<br/>déterministe"]
  BUS["ETA bus<br/>× k_pluie"] --> PL
  SC --> PL["Heure de départ<br/>= début − trajet − attente − marge"]
  PL --> F{{"Faits vérifiés<br/>JSON"}}
  F --> LLM["LLM<br/>verbalise"]
  LLM --> R(["« Partez à 17h42 »"])
  classDef calc fill:#e7eef4,stroke:#2f6f9f,color:#0f2a3d
  classDef facts fill:#fdf1dd,stroke:#e8a33d,stroke-width:2px,color:#6b3d05
  classDef llm fill:#163a52,stroke:#0f2a3d,color:#ffffff
  classDef out fill:#eaf6ef,stroke:#6fbf8e,stroke-width:2px,color:#173d26
  class Q,C,EV,SC,BUS,PL calc
  class F facts
  class LLM llm
  class R out
```

<div class="case" markdown>**Pourquoi ?** Un horaire inventé par un LLM peut faire rater un bus. Un horaire **calculé** se **teste**. Le LLM ne fait que rendre ces faits chaleureux et lisibles.</div>

---

## Le Trigger : décider *quand* agir

<div class="grid2" markdown>
<div markdown>
| PM2.5 (µg/m³) | LED | Message |
|---|---|---|
| ≤ 15 | <span class="tag leaf">VERT</span> | Air bon |
| 15-35 | <span class="tag amber">JAUNE</span> | Sensibles : limitez l'effort |
| 35-55 | <span class="tag hot">ORANGE</span> | Évitez l'attente prolongée |
| 55-150 | <span class="tag" style="background:#c92a2a">ROUGE</span> | Masque, lieu couvert |
| > 150 | <span class="tag" style="background:#7048e8">VIOLET</span> | Évitez l'extérieur |

<p class="small">+ pulsation si T° ressentie ≥ 32 °C (rapide ≥ 38 °C)</p>
</div>
<div markdown>
<img src="../assets/livre/hysteresis.svg" style="max-height:80mm">

<p class="small">Une <strong>hystérésis</strong> évite la LED qui clignote entre deux couleurs à chaque bouffée de poussière.</p>
</div>
</div>

<div class="case" markdown>Les seuils sont **pédagogiques** (inspirés de l'OMS 2021) : on les **calibre**, on ne les présente jamais comme un avis médical.</div>

---

## L'énergie : le maillon qu'on oublie… jusqu'à la panne

<div class="grid2" markdown>
<div markdown>
<img src="../assets/livre/energie.svg" style="max-height:96mm">
</div>
<div markdown>
**Budget de l'abri : ~30-40 Wh/jour**

- SDS011 allumé **30 s par minute** seulement (duty-cycle)
- LED **plafonnées**, baissées la nuit
- LoRa : 0,4 s d'émission par minute, **< 1 %** du temps
- Panneau 20 W + LiFePO4 = plusieurs jours sans soleil

<div class="callout amber" markdown>**Frugalité = robustesse.** Moins on consomme, moins on tombe en panne, et plus on peut déployer d'abris.</div>
</div>
</div>

---

<!-- slide: dark section -->
<div class="num">2</div>

# Le patron, en vrai

Un système complet qui tourne déjà : à vous de le cloner, de le casser et de le transposer

---

## L'architecture d'ensemble

```mermaid
flowchart LR
  CAP["Capteurs<br/>SDS011 · BME280"] --> ESP["ESP32<br/>nœud"]
  ESP --> LED["Bandeau LED"]
  ESP -- "LoRa 868" --> GW["Passerelle<br/>LoRa"]
  GW -- "HTTPS" --> API["FastAPI<br/>main.py"]
  API -. "alerte pluie" .-> GW
  PH["Téléphone<br/>chauffeur"] -- "GPS 5 s" --> API
  OM["Open-Meteo"] --> API
  EV["Événements"] --> API
  API --> DB[("SQLite<br/>base froide")]
  API --> LLM["LLM"]
  DB --> HM["Heatmap<br/>IDW"]
  USER["Usager"] <--> API
  classDef terrain fill:#eaf6ef,stroke:#6fbf8e,color:#173d26
  classDef cloud fill:#e7eef4,stroke:#2f6f9f,color:#0f2a3d
  classDef ext fill:#163a52,stroke:#0f2a3d,color:#ffffff
  classDef radio fill:#fdf1dd,stroke:#e8a33d,stroke-width:2px,color:#6b3d05
  class CAP,ESP,LED terrain
  class API,DB,LLM,HM cloud
  class OM,EV,USER,PH ext
  class GW radio
```

<p class="small">Tout est dans le dépôt : <code>firmware/</code> · <code>backend/</code> · <code>spatial/</code> · <code>tests/</code></p>

---

## Démo 1 : la boucle chaude de l'abri

<div class="grid2 top" markdown>
<div markdown>
**En direct**

1. Souffler près du SDS011 → la LED passe **du vert à l'orange**
2. Un doigt sur le BME280 → la T° ressentie monte → **pulsation**
3. Le serveur annonce la pluie → **point bleu** qui court
4. Le bus approche → `GET /abris/ABRI-01/attente`

```json
{"eta_min": 5.2, "coeff_pluie": 1.0,
 "air": {"niveau": "ORANGE",
  "message": "évitez l'attente prolongée"}}
```
</div>
<div markdown>
**Ce que ça illustre**

- Capteur → Transmission → Modèle → Trigger → Action, en **60 secondes**
- **ETA = distance × 1,3 / vitesse × k_pluie**
- `k_pluie` = **défaut** aujourd'hui, **appris** demain (boucle froide)

<div class="callout leaf" markdown>Plan B si le matériel boude : `backend/demo.sh` simule la passerelle avec `curl`. **Une démo ne doit jamais dépendre du Wi-Fi.**</div>
</div>
</div>

---

## Démo 2 : l'Assistant Citoyen

<div class="grid2 top" markdown>
<div markdown>
**« Qu'est-ce que je vais pouvoir faire aujourd'hui ? »**
*profil : femme enceinte · centre-ville · pluie probable 80 %*

1. Le code filtre : pluie → **lieux couverts** d'abord
2. Le code calcule : marche + attente bus + trajet + marge
3. Le LLM reçoit **uniquement** ces faits

> « L'exposition photo du Centre culturel est couverte : partez à **15h50** de l'abri Grand Marché, le bus est dans 6 min. »
</div>
<div markdown>
**Ce que ça illustre**

- La **fusion** de 5 sources : abris, Open-Meteo, bus, événements, usager
- La **transparence** : la réponse renvoie aussi le JSON `faits`, et chaque chiffre est traçable
- La **donnée locale** (les événements de Lomé) : c'est *vous* qui la collectez

<div class="callout amber" markdown>Testé sans réseau ni clé : `pytest -q` simule météo et LLM.</div>
</div>
</div>

---

## Démo 3 : la boucle froide, ou la Spatial Intelligence

<img src="../assets/idw_principe.svg" style="max-height:88mm">

<div class="grid3 top small" markdown>
<div markdown>**Q1.** Où sont les poches bleues de la couche « écart aux témoins » ? *Autour des abris végétalisés.*</div>
<div markdown>**Q2.** `--power 2` → `4` : que se passe-t-il ? *La « portée » de chaque capteur se réduit.*</div>
<div markdown>**Q3.** 18 points suffisent-ils à conclure ? *Non : il faut un témoin, la durée, l'appariement.*</div>
</div>

---

## Prouver plutôt qu'affirmer : le plan d'expérience

<div class="grid2" markdown>
<div markdown>
**Le toit végétal rafraîchit-il vraiment ?**

- Un abri **végétalisé** et un abri **témoin**, mêmes capteurs, même rue
- Comparaison **heure par heure** (vue SQL `v_effet_vegetal`)
- Au moins **5 jours** consécutifs, et deux capteurs co-localisés pour calibrer

```sql
SELECT ROUND(AVG(delta_temp_c), 2)
FROM v_effet_vegetal;   -- négatif = plus frais
```
</div>
<div markdown>
<img src="../assets/livre/capteur-situe.svg" style="max-height:92mm">
</div>
</div>

<div class="case" markdown>**C'est la boucle froide qui transforme un gadget en argument de politique publique :** « −2 °C mesurés sous l'abri végétalisé, sur 12 jours ».</div>

---

## Les 4 tests de boucle, avant de dire « ça marche »

<div class="grid2" markdown>
<div markdown>
<img src="../assets/livre/tests-boucle.svg" style="max-height:96mm">
</div>
<div markdown>
| Test | Sur l'abri |
|---|---|
| **Énergie** | 48 h sur batterie, Wh/jour mesurés |
| **Mesure** | souffle → PM2.5 monte ; capteur vs Open-Meteo |
| **Trigger** | seuil franchi → bonne couleur, pas de clignotement |
| **Action** | un usager comprend la LED **sans explication** |
</div>
</div>

---

<!-- slide: dark section -->
<div class="num">3</div>

# Le mois

Quatre sprints, quatre jalons. Chaque semaine, on montre une preuve.

---

## Un mois, quatre sprints, quatre jalons

<img src="../assets/mois_4_sprints.svg" style="width:100%;max-height:125mm">

---

## Ce que chaque semaine doit produire

| | Thème | Livrables | Jalon : on passe si… |
|---|---|---|---|
| **S1** | Cadrer & brancher | L1 Canevas · L2 Matrice boucle · L3 Rôles · L4 Dépôt Git | **J1** une mesure réelle de *votre* capteur est dans *votre* base |
| **S2** | Adapter & fiabiliser | L5 Câblage + budget énergie · L6 Boîtier · L7 Journal des pannes | **J2** 48 h de fonctionnement sans intervention |
| **S3** | Collecter & analyser | L8 Plan d'expérience · L9 Données ≥ 5 j · L10 Carte/graphique + limites | **J3** l'analyse répond à *votre* question |
| **S4** | Valider & convaincre | L11 Retours usagers · L12 Démo + vidéo · L13 Soutenance | **J4** la démo se rejoue sans vous |

<div class="case" markdown>Le **guide étudiant** détaille chaque livrable : **pourquoi, quoi, comment, quand, où**, et « c'est fini quand… ».</div>

---

## Le rythme d'une semaine qui avance

<div class="grid3 top" markdown>
<div class="callout" markdown>
### Lundi : cap
- relire le jalon visé
- 1 objectif par métier
- 15 min, debout
</div>
<div class="callout leaf" markdown>
### Mar → jeu : faire
- terrain le matin (fraîcheur)
- code l'après-midi
- **commit chaque soir**
</div>
<div class="callout amber" markdown>
### Vendredi : preuve
- démo de 5 min au groupe
- jalon franchi ? capture !
- 3 lignes de « leçons »
</div>
</div>

<div class="case" markdown>**Règle des 48 h :** bloqué plus de 2 jours sur un maillon ? On **simule** ce maillon (données factices, `curl`) et on avance sur les autres. On y reviendra.</div>

---

## Transposer : la même ossature, partout dans la ville

| Terrain | Capteur | Trigger | Action chaude | Question froide |
|---|---|---|---|---|
| 🛒 **Marché couvert** | T°, CO₂, comptage | CO₂ > 1200 ppm | LED « aérez », message aux commerçants | Quelles allées surchauffent, à quelle heure ? |
| 🏫 **Cour d'école** | T° de surface, ombre | T° ressentie ≥ 35 °C | Récréation à l'ombre, brumisateur | Quels arbres planter, et où ? |
| 🏥 **File d'un centre de santé** | Comptage, T° | attente > 45 min | Affichage du temps d'attente | Quelles heures conseiller aux patients ? |
| 🌊 **Caniveau / rue inondable** | Niveau d'eau | Niveau > seuil | Alerte riverains, panneau | Quelles rues curer en priorité ? |

<div class="case" markdown>**À vous dans 10 minutes :** choisissez *votre* terrain, puis remplissez le canevas de transposition.</div>

---

## Les 6 pièges qui coulent un projet en 1 mois

<div class="grid2 top" markdown>
<div markdown>
1. ❌ **Commencer par le code** → ✅ commencer par la décision de l'usager
2. ❌ **Le capteur parfait** → ✅ le capteur qui marche **lundi**
3. ❌ **Oublier l'énergie** → ✅ budget Wh/jour dès S1
</div>
<div markdown>
4. ❌ **Pas de témoin** → ✅ un point de comparaison dès S3
5. ❌ **Le LLM qui invente** → ✅ le code calcule, le LLM verbalise
6. ❌ **La démo qui dépend du Wi-Fi** → ✅ vidéo de secours + simulation
</div>
</div>

<div class="callout navy" markdown>**L'état d'esprit :** chaque semaine, quelque chose de **vrai** tourne **dehors**. Imparfait mais vivant vaut mieux que parfait mais dans un tiroir.</div>

---

## Règles de bonne conduite terrain

<div class="grid2 top" markdown>
<div class="callout" markdown>
### ⚡ Sécurité
Batteries lithium protégées, boîtier IP65, câbles fixés. **Jamais** sur du mobilier public sans l'accord de son propriétaire.
</div>
<div class="callout" markdown>
### 🔒 Données personnelles
La position d'un chauffeur est une donnée personnelle : **consentement**, minimisation, rien en clair.
</div>
<div class="callout" markdown>
### 🩺 Honnêteté sanitaire
Un capteur low-cost non calibré ne dit **jamais** qu'un air est « sans danger ».
</div>
<div class="callout" markdown>
### 🔁 Reproductibilité
Tout résultat se **régénère** depuis la base et le code du dépôt.
</div>
</div>

---

## Comment vous serez évalués (100 points)

<div class="grid2" markdown>
<div markdown>
| Critère | Pts |
|---|---|
| Pertinence territoriale : Pourquoi / Où | 20 |
| Les deux boucles, de bout en bout | 25 |
| Données réelles honnêtes (témoin, calibration, limites) | 20 |
| Analyse froide et conclusions justifiées | 20 |
| Code, dépôt, documentation, communication | 15 |
</div>
<div markdown>
**Soutenance : 15 min + 5 min de questions**

- 2 min · Pourquoi et territoire
- 6 min · démo live des deux boucles
- 4 min · résultats froids et limites
- 3 min · retours usagers et suite
</div>
</div>

---

<!-- slide: dark section -->
<div class="num">4</div>

# À vous !

30 minutes · canevas de transposition · en équipe

---

## Atelier : le canevas de transposition

<div class="grid3 top small" markdown>
<div class="callout" markdown>
### 1 · Humain (10 min)
- **Pourquoi** : quelle décision améliorer ?
- **Usager** : qui, quand, quelle vulnérabilité ?
- **Environnement externe** : chaleur, poussière, foule, coupures ?
</div>
<div class="callout amber" markdown>
### 2 · Boucle (12 min)
- 6 maillons : Énergie → … → Action
- **Chaude** : quel seuil, quelle action ?
- **Froide** : quelle question trancher en 1 mois ?
</div>
<div class="callout leaf" markdown>
### 3 · Preuve (8 min)
- **Où** exactement (GPS, hauteur) ?
- **Témoin** : à quoi comparer ?
- **Succès** : quel chiffre dans un mois ?
</div>
</div>

<div class="case" markdown>**Question de l'animateur à chaque table :** « Quel est ton environnement externe ? Et qui, concrètement, décide mieux grâce à toi ? »</div>

---

## Restitution flash : 1 minute par équipe

<div class="grid2" markdown>
<div markdown>
<p class="big">Notre phrase-projet</p>

> « À **[lieu]**, **[usager]** décide mieux de **[décision]** parce que notre artefact mesure **[grandeur]** et déclenche **[action]**. Dans un mois, nous prouverons **[effet chiffré]** en le comparant à **[témoin]**. »
</div>
<div markdown>
**Avant de partir :**

- ✅ photo du canevas dans le dépôt (`docs/canevas.jpg`)
- ✅ les rôles Électronique / Software / Design attribués
- ✅ le jalon **J1** noté dans l'agenda de l'équipe
- ✅ le guide étudiant ouvert sur la fiche **L1**
</div>
</div>

---

<!-- slide: dark center -->
# Penser l'espace, déployer le réel.

### Dans un mois, quelque part dans Lomé, quelqu'un décidera mieux grâce à vous.

<p style="margin-top:12mm;color:#8fb3cc">Le patron : <code>communalis_smart_bus_shelter</code> · Les livrables : <code>atelier/etudiants/Guide_Etudiant_Livrables.pdf</code></p>
