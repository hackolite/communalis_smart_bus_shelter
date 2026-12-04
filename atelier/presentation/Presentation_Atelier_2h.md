<!-- slide: dark cover photo -->
<div class="kicker">Atelier 2 heures · Bootcamp de Lomé</div>

# Un projet terrain en 1 mois

## De l'idée au capteur qui change une décision, avec la méthode « Penser l'Espace, Déployer le Réel »

<img src="../assets/boucle_abri.svg" style="max-height:78mm;margin-top:6mm">

Fil rouge : **l'Abri Bus Intelligent** et **l'Assistant Citoyen**, version atelier : **des PC, Internet, et un terrain simulé**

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

## Le mobilier urbain à développer : l'abri bus intelligent

<div class="mobilier" markdown>
<div class="photo-annotee">
<img src="../assets/abri_bus_intelligent.jpg" alt="L'abri bus intelligent à Lomé : toit solaire, afficheur, capteurs, mur végétal">
<span class="pin" style="left:57%;top:12%">1</span>
<span class="pin" style="left:30%;top:28%">2</span>
<span class="pin" style="left:63%;top:49%">3</span>
<span class="pin" style="left:74%;top:37%">4</span>
<span class="pin" style="left:33%;top:54%">5</span>
<span class="pin" style="left:43%;top:80%">6</span>
<span class="credit">Visuel d'intention (image générée), pas un abri existant</span>
</div>
<div markdown>
1. **Toit solaire** · *Énergie* : l'abri s'alimente seul
2. **Afficheur** · *Action* : bus, qualité de l'air, température sous l'abri
3. **Boîtiers à persiennes** · *Capteur* : PM2.5, température, humidité à 1,5-2 m
4. **Mur végétal** · actionneur physique, dont l'effet se **prouve** contre un abri témoin
5. **Borne** · l'**Assistant citoyen**
6. **Le banc, à l'ombre** · l'usager, au centre de la boucle
</div>
</div>

<div class="case" markdown>**C'est l'objet que le mois construit.** En atelier, chaque élément matériel a son **jumeau logiciel** : l'afficheur devient la page `/ecran`, les capteurs deviennent Open-Meteo + le simulateur.</div>

---

## Le besoin, en clair : ce qu'on a, ce qu'on n'a pas

<div class="grid3 top" markdown>
<div class="callout leaf" markdown>
### ✅ Ce que nous avons
- des **ordinateurs**
- **Internet**
- Python, une API, une base
- **Open-Meteo** : météo et qualité de l'air, gratuites, à n'importe quel point de Lomé
- de **vrais usagers**, à de vrais arrêts
</div>
<div class="callout off-block" markdown>
### <span class="absent">ABSENT</span> Ce que nous n'avons pas
- <span class="off">capteurs SDS011, BME280</span>
- <span class="off">cartes ESP32, bandeau LED</span>
- <span class="off">passerelle LoRa</span>
- <span class="off">panneau solaire, batterie</span>
- <span class="off">bus équipés d'un GPS</span>
</div>
<div class="callout teal" markdown>
### <span class="sim">SIMULÉ</span> Donc on simule le terrain
- **capteur virtuel** = Open-Meteo à la position de l'abri
- **bus virtuels** qui roulent sur la ligne et **poussent leur GPS** toutes les 5 s
- **passerelle virtuelle** = un script qui envoie le **même JSON**
- **LED virtuelle** = un écran web
</div>
</div>

<div class="case" markdown>**Votre mission :** faire tourner, sur vos PC, la boucle **complète** (données → API → base → décision) pour qu'à un arrêt de Lomé, un usager sache s'il doit **attendre, s'abriter ou partir**. Puis **prouver** que votre chaîne dit vrai.</div>

---

## Même boucle, maillons remplacés : rien d'autre ne change

| Maillon | Prévu sur le terrain | Dans l'atelier : ce que vous faites | |
|---|---|---|---|
| **Énergie** | <span class="off">solaire 20 W + LiFePO4</span> | PC sur secteur ; délestage → le script **tamponne** et renvoie | <span class="tag leaf">RÉEL</span> |
| **Capteur** air, chaleur | <span class="off">SDS011 + BME280</span> | **Open-Meteo** aux coordonnées de l'abri (+ effets locaux simulés) | <span class="tag leaf">RÉEL</span> <span class="sim">SIMULÉ</span> |
| **Capteur** bus | <span class="off">GPS du téléphone chauffeur</span> | **bus virtuels** sur le tracé de la ligne, position toutes les 5 s | <span class="sim">SIMULÉ</span> |
| **Transmission** | <span class="off">LoRa 868 → passerelle</span> | `simulateur.py` → HTTPS, **même trame JSON** | <span class="tag leaf">RÉEL</span> |
| **Modèle · Trigger** | seuils, ETA × k_pluie | **inchangés** : c'est le même backend | <span class="tag leaf">RÉEL</span> |
| **Action** | <span class="off">bandeau LED</span> | écran web `/ecran` + minutes d'attente + assistant | <span class="tag leaf">RÉEL</span> |

<div class="case" markdown>**Le jour où le matériel arrive**, on arrête le simulateur et on branche la passerelle. **Le backend, la base et l'analyse ne bougent pas.** Et chaque donnée simulée est **étiquetée** `capteur_virtuel` : on ne ment jamais sur sa source.</div>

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
- **Ingénierie système** : respecter les flux et les contraintes (<span class="off">radio, poussière</span> ici : quotas d'API, délestages, coupures réseau)
- **Prototypage frugal** : livrer vite, sans dépendance lourde au cloud

<div class="callout amber" markdown>Un projet terrain réussi, c'est **les trois à la fois** : il touche quelqu'un, il tient dehors, et il existe *cette semaine*.</div>
</div>
</div>

---

## Simon : l'artefact est une interface

```mermaid
flowchart LR
  X["ESP32 · capteurs · LoRa · plante<br/>(absents de l'atelier)"]
  I["Environnement interne<br/>simulateur · API · base<br/>logiciel"]
  A(["Artefact<br/>Abri bus intelligent"])
  E["Environnement externe<br/>chaleur · poussière · pluie<br/>usagers vulnérables"]
  X -.-> I
  I <--> A <--> E
  classDef off fill:#f1f3f5,stroke:#adb5bd,stroke-dasharray:5 4,color:#8a98a3
  class X off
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
| **Énergie** | <span class="off">Solaire 20 W + LiFePO4, duty-cycle SDS011</span> PC sur secteur, tampon anti-délestage | Serveur sur secteur ; coût = appels LLM |
| **Capteur** | <span class="off">SDS011, BME280, GPS chauffeur</span> Open-Meteo à l'abri, bus virtuels | Question + position de l'usager, événements, Open-Meteo |
| **Transmission** | <span class="off">LoRa 868 MHz → passerelle</span> simulateur → HTTPS | HTTPS REST (PWA, bot) |
| **Modèle** | Seuils OMS, T° ressentie, ETA × k_pluie | Scoring déterministe + LLM qui verbalise |
| **Trigger** | Cycle 60 s, seuil franchi, pluie annoncée | Requête de l'usager (ou 6h30) |
| **Action** | <span class="off">LED, ombre végétale</span> écran `/ecran`, minutes d'attente | « Partez à 17h42, privilégiez le lieu couvert » |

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
écran rouge · « bus dans 6 min » · alerte pluie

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
    S["Capteurs virtuels · bus simulés<br/>Open-Meteo"] --> R["Règles à seuils<br/>ETA · alerte pluie"] --> A["Écran · message<br/>réponse LLM"]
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
| **Où** | <span class="off">sous l'abri, à 1,5-2 m</span> les **coordonnées GPS exactes** de l'abri (c'est là qu'on interroge Open-Meteo) |
| **Quand** | Toutes les 60 s ; pic 7h-9h ; Harmattan nov.-mars |
| **Comment** | <span class="off">ESP32 + LoRa</span> simulateur + FastAPI + SQLite |
</div>
</div>

<div class="case" markdown>**Le « Où » est une donnée, pas un décor.** Open-Meteo calcule sur une **maille de plusieurs kilomètres** : il ne voit ni l'ombre de l'abri, ni le pot d'échappement du bus. Dites-le, et dites ce que le simulateur ajoute.</div>

---

## La matrice des métiers : une même grille pour trois profils

<div class="grid2" markdown>
<div markdown>
<img src="../assets/livre/matrice-metiers.svg" style="max-height:96mm">
</div>
<div markdown>
| | Ce qu'il apporte à l'abri |
|---|---|
| <span class="off">⚡ Électronique : câblage, boîtier</span> | |
| 🛰️ **Terrain virtuel** | simulateur, Open-Meteo, pannes, budget d'appels, fiches du futur matériel |
| 💻 **Software** | API FastAPI, schéma SQL, tests |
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
| PM2.5 (µg/m³) | Écran | Message |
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

<p class="small">Une <strong>hystérésis</strong> évite l'écran qui clignote entre deux couleurs à chaque bouffée de poussière.</p>
</div>
</div>

<div class="case" markdown>Les seuils sont **pédagogiques** (inspirés de l'OMS 2021) : on les **calibre**, on ne les présente jamais comme un avis médical.</div>

---

## L'énergie : le maillon qu'on oublie… jusqu'à la panne

<div class="grid2" markdown>
<div markdown>
<img class="grise" src="../assets/livre/energie.svg" style="max-height:96mm">
</div>
<div markdown>
<p class="small"><span class="absent">SUR LE TERRAIN</span> <span class="off">budget ~30-40 Wh/jour, SDS011 en duty-cycle, LED plafonnées, LoRa &lt; 1 % du temps, panneau 20 W + LiFePO4</span></p>

**Dans l'atelier, l'énergie reste un maillon :**

- **délestages** : le PC s'éteint, Internet tombe… le simulateur **tamponne** les trames et les renvoie au retour du réseau
- **budget d'appels** : Open-Meteo gratuit ≈ 10 000 appels/jour ; 3 abris × 2 appels / 10 min ≈ **860 / jour**
- **coût** : chaque réponse du LLM se paie

<div class="callout amber" markdown>**Frugalité = robustesse.** Moins on appelle, moins on stocke, moins on tombe en panne, et plus on peut ajouter d'abris.</div>
</div>
</div>

---

<!-- slide: dark section -->
<div class="num">2</div>

# Le patron, en vrai

Un système complet qui tourne déjà, **même sans matériel** : à vous de le cloner, de le casser et de le transposer

---

## L'architecture d'ensemble

```mermaid
flowchart LR
  CAP["Capteurs<br/>SDS011 · BME280"] -.-> ESP["ESP32<br/>nœud"]
  ESP -. "LoRa 868" .-> GW["Passerelle<br/>LoRa"]
  GW -.-> API
  PH["Téléphone<br/>chauffeur"] -.-> API
  OM["Open-Meteo"] --> SIM["simulateur.py<br/>capteurs virtuels<br/>bus virtuels · tampon"]
  SIM -- "HTTPS · même JSON<br/>trames 60 s · GPS 5 s" --> API["FastAPI<br/>main.py"]
  OM --> API
  EV["Événements"] --> API
  API --> DB[("SQLite<br/>base froide")]
  API --> LLM["LLM"]
  API --> ECR["Écran /ecran<br/>LED virtuelle"]
  DB --> HM["Heatmap<br/>IDW"]
  USER["Usager"] <--> API
  classDef off fill:#f1f3f5,stroke:#adb5bd,stroke-dasharray:5 4,color:#8a98a3
  classDef sim fill:#e3f6f8,stroke:#0c8599,stroke-width:2px,color:#0b4f5a
  classDef cloud fill:#e7eef4,stroke:#2f6f9f,color:#0f2a3d
  classDef ext fill:#163a52,stroke:#0f2a3d,color:#ffffff
  class CAP,ESP,GW,PH off
  class SIM,ECR sim
  class API,DB,LLM,HM cloud
  class OM,EV,USER ext
```

<p class="small">En pointillés gris : le matériel absent (son code reste dans <code>firmware/</code>). En bleu-vert : ce qui le remplace (<code>simulateur/</code>, <code>backend/ecran.html</code>). Le reste ne change pas.</p>

---

## Démo 1 : la boucle chaude de l'abri

<div class="grid2 top" markdown>
<div markdown>
**En direct, sans matériel**

1. `python simulateur/simulateur.py` → les trames arrivent, l'écran `/ecran` s'allume
2. <span class="off">souffler sur le SDS011</span> `--pm25 45` → l'écran passe **à l'orange**
3. <span class="off">doigt sur le BME280</span> `--plus-chaud 8` → **pulsation**
4. Les bus virtuels roulent → `GET /abris/ABRI-01/attente`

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

<div class="callout leaf" markdown>Plan B sans Internet : `--hors-ligne` (météo synthétique) ou `backend/demo.sh` (`curl` pur). **Une démo ne doit jamais dépendre du Wi-Fi.**</div>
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

- La **fusion** de 5 sources : abris, Open-Meteo, bus (simulés), événements, usager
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
<span class="tag cold">VALIDATION</span> **Votre chaîne dit-elle vrai ?**
Le simulateur cache une vérité : **−1,8 °C à 14h** sous l'abri végétalisé. Votre analyse doit la **retrouver**.

```sql
SELECT ROUND(AVG(delta_temp_c), 2) FROM v_effet_vegetal
WHERE substr(heure, 12, 2) BETWEEN '13' AND '15';
```

<span class="tag leaf">QUESTION RÉELLE</span> **Sur l'historique Open-Meteo** (jusqu'à 92 jours) : combien d'heures par jour le ressenti dépasse 38 °C au Grand Marché ? À quelles heures conseiller le bus ?
</div>
<div markdown>
<img class="grise" src="../assets/livre/capteur-situe.svg" style="max-height:80mm">
<p class="small"><span class="off">abri végétalisé + abri témoin, mêmes capteurs, même rue, 12 jours</span> : pour le jour où le matériel arrive</p>
</div>
</div>

<div class="case" markdown>**Honnêteté :** ce mois-ci, on ne prouve **pas** que le toit rafraîchit (il n'y a pas de toit). On prouve que la **chaîne sait le mesurer**, et on répond à une **vraie** question sur des données réelles. C'est déjà un argument pour financer le premier abri.</div>

---

## Les 4 tests de boucle, avant de dire « ça marche »

<div class="grid2" markdown>
<div markdown>
<img src="../assets/livre/tests-boucle.svg" style="max-height:96mm">
</div>
<div markdown>
| Test | Sur l'abri |
|---|---|
| **Énergie** | <span class="off">48 h sur batterie</span> 48 h sur PC, une coupure rattrapée par le tampon |
| **Mesure** | <span class="off">souffle → PM2.5 monte</span> `--pm25 45` → la base suit ; trame vs Open-Meteo brut |
| **Trigger** | seuil franchi → bonne couleur, pas de clignotement |
| **Action** | à un **vrai** arrêt, un usager comprend l'écran **sans explication** |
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
| **S1** | Cadrer & brancher | L1 Canevas · L2 Matrice boucle · L3 Rôles · L4 Dépôt Git | **J1** une trame de *votre* capteur virtuel est dans *votre* base |
| **S2** | Adapter & fiabiliser | L5 <span class="off">Câblage + énergie</span> Flux + budget d'appels · L6 <span class="off">Boîtier</span> Capteur virtuel honnête · L7 Journal des pannes | **J2** 48 h sans intervention, coupures comprises |
| **S3** | Collecter & analyser | L8 Plan d'expérience · L9 Données ≥ 5 j · L10 Carte/graphique + limites | **J3** l'analyse répond à *votre* question **et** retrouve la vérité du simulateur |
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
- terrain le matin : relever les abris, observer, interroger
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

<div class="case" markdown>**Règle des 48 h :** bloqué plus de 2 jours sur un maillon ? On le **simule plus simplement** (`--hors-ligne`, données factices, `curl`) et on avance sur les autres. On y reviendra.</div>

---

## Transposer : la même ossature, partout dans la ville

| Terrain | Capteur : <span class="off">matériel</span> → sans matériel | Trigger | Action chaude | Question froide |
|---|---|---|---|---|
| 🛒 **Marché couvert** | <span class="off">CO₂, comptage</span> T° Open-Meteo + fréquentation simulée | CO₂ > 1200 ppm | écran « aérez », message aux commerçants | Quelles allées surchauffent, à quelle heure ? |
| 🏫 **Cour d'école** | <span class="off">T° de surface</span> ressenti + indice UV Open-Meteo | T° ressentie ≥ 35 °C | Récréation à l'ombre | Quels arbres planter, et où ? |
| 🏥 **File d'un centre de santé** | <span class="off">comptage</span> arrivées de patients simulées | attente > 45 min | Affichage du temps d'attente | Quelles heures conseiller aux patients ? |
| 🌊 **Caniveau / rue inondable** | <span class="off">niveau d'eau</span> pluie Open-Meteo + niveau simulé | Niveau > seuil | Alerte riverains | Quelles rues curer en priorité ? |

<div class="case" markdown>**À vous dans 10 minutes :** choisissez *votre* terrain, puis remplissez le canevas de transposition.</div>

---

## Les 7 pièges qui coulent un projet en 1 mois

<div class="grid2 top" markdown>
<div markdown>
1. ❌ **Commencer par le code** → ✅ commencer par la décision de l'usager
2. ❌ **Attendre le matériel** → ✅ simuler **lundi**, brancher plus tard
3. ❌ **Oublier l'énergie** → ✅ délestages et quotas d'API prévus dès S1
</div>
<div markdown>
4. ❌ **Pas de témoin** → ✅ un point de comparaison dès S3
5. ❌ **Le LLM qui invente** → ✅ le code calcule, le LLM verbalise
6. ❌ **La démo qui dépend du Wi-Fi** → ✅ vidéo de secours + `--hors-ligne`
7. ❌ **Faire passer le simulé pour du réel** → ✅ chaque donnée étiquetée
</div>
</div>

<div class="callout navy" markdown>**L'état d'esprit :** chaque semaine, quelque chose de **vrai** tourne **dehors**. Imparfait mais vivant vaut mieux que parfait mais dans un tiroir.</div>

---

## Règles de bonne conduite terrain

<div class="grid2 top" markdown>
<div class="callout" markdown>
### ⚡ Sécurité
<span class="off">Batteries lithium, boîtier IP65.</span> À un vrai arrêt : prudence au bord de la route, on se présente, on ne laisse **aucun** PC ou téléphone sans surveillance.
</div>
<div class="callout" markdown>
### 🔒 Données personnelles
Les bus sont simulés, mais les **retours d'usagers** sont réels : **consentement**, anonymat, rien en clair.
</div>
<div class="callout" markdown>
### 🩺 Honnêteté des données
Open-Meteo est un **modèle** à maille de plusieurs km, pas un capteur. Simulé = étiqueté. Jamais « air sans danger ».
</div>
<div class="callout" markdown>
### 🔁 Reproductibilité
Tout résultat se **régénère** depuis le code du dépôt (`--graine 42` : même simulation, mêmes chiffres).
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
| Données honnêtes (réel / simulé étiqueté, témoin, vérité retrouvée, limites) | 20 |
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
- 6 maillons : Énergie → … → Action, et pour chaque maillon matériel, son **jumeau simulé**
- **Chaude** : quel seuil, quelle action ?
- **Froide** : quelle question trancher en 1 mois ?
</div>
<div class="callout leaf" markdown>
### 3 · Preuve (8 min)
- **Où** exactement (GPS de l'abri) ?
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
- ✅ les rôles Terrain virtuel / Software / Design attribués
- ✅ la liste de ce qui sera **réel** et de ce qui sera **simulé**
- ✅ le jalon **J1** noté dans l'agenda de l'équipe
- ✅ le guide étudiant ouvert sur la fiche **L1**
</div>
</div>

---

<!-- slide: dark center photo -->
# Penser l'espace, déployer le réel.

### Dans un mois, quelque part dans Lomé, quelqu'un décidera mieux grâce à vous.

<p style="margin-top:12mm;color:#8fb3cc">Le patron : <code>communalis_smart_bus_shelter</code> · Les livrables : <code>atelier/etudiants/Guide_Etudiant_Livrables.pdf</code></p>
