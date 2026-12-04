<div class="cover" markdown>
<div class="kicker">Guide animateur · Atelier 2 heures</div>

# Animer « Un projet terrain en 1 mois »

## Déroulé minute par minute, script, matériel et plans B

Tout ce qu'il faut pour animer l'atelier de lancement, avec la méthode « Penser l'Espace, Déployer le Réel » et le patron **Abri Bus Intelligent + Assistant Citoyen**.

<img src="assets/atelier_2h.svg" alt="Déroulé de l'atelier de 2 heures">

<div class="foot">Supports : presentation/Presentation_Atelier_2h.pdf · etudiants/Guide_Etudiant_Livrables.pdf · docs/Dossier_Technique_Abri_Bus.pdf</div>
</div>

# 1. L'atelier en un coup d'œil

**Intention :** en 2 heures, chaque équipe repart avec **une méthode** (6 maillons, 2 boucles), **un patron** qui marche, **un sujet cadré** et **le premier jalon** dans son agenda.

| Horaire | Bloc | Slides | Ce que font les étudiants | Sortie attendue |
|---|---|---|---|---|
| 0:00-0:10 | **Accroche** | 1-4 | écoutent, réagissent à la scène de 7h40 | l'envie, et le problème posé |
| 0:10-0:40 | **La méthode** | 5-16 | répondent aux questions-flash | les 6 maillons, les 2 boucles, les 5 questions |
| 0:40-1:05 | **Le patron en direct** | 17-23 | regardent, puis cassent la démo | « ça marche vraiment, je peux le refaire » |
| 1:05-1:20 | **Le mois** | 24-31 | découvrent les livrables, posent leurs questions | le calendrier et la grille d'évaluation |
| 1:20-1:50 | **À vous !** | 32-33 | remplissent le canevas en équipe | un canevas rempli par équipe |
| 1:50-2:00 | **Flash restitution** | 34-35 | 1 minute par équipe | une phrase-projet validée |

<div class="callout amber" markdown>
**Si vous n'aviez qu'une phrase à faire retenir :** « Chaque semaine, quelque chose de **vrai** tourne **dehors**, et on le **prouve** vendredi. »
</div>

# 2. Préparer (J-7 à J-0)

<div class="grid2" markdown>
<div markdown>
### Matériel

<div class="checklist" markdown>

- Vidéoprojecteur + PDF de la présentation (hors ligne)
- Un nœud abri monté : ESP32, SDS011, BME280, bandeau LED, alimentation
- Un PC avec le dépôt cloné et le backend prêt
- Une rallonge multiprise + un câble USB de secours
- Guide étudiant : 1 imprimé par équipe (ou le PDF partagé)
- Canevas vierge en A3 (page « Ton canevas vierge ») : 1 par équipe
- Post-it de 3 couleurs, gros feutres, chronomètre visible

</div>
</div>
<div markdown>
### Tests techniques (J-1)

```bash
cd backend
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r ../spatial/requirements.txt
cp .env.example .env && set -a && . ./.env && set +a
python ../data/make_demo_events.py
python -m http.server 8001 -d ../data &
uvicorn main:app --port 8000
./demo.sh            # dans un 2ᵉ terminal
cd .. && pytest -q
python spatial/heatmap.py --n 18
```
```

<p class="small">Ouvrez <code>heatmap_lome.html</code> dans le navigateur <strong>avant</strong> l'atelier (onglet prêt).</p>
</div>
</div>

<div class="callout navy" markdown>
**Plan B systématique.** Si le matériel ou le réseau tombe : `demo.sh` simule la passerelle avec `curl`, `pytest -q` simule météo et LLM, et la heatmap est déjà générée. **Aucune démo ne doit dépendre du Wi-Fi.** Filmez la démo matériel la veille (30 s) : c'est votre vidéo de secours.
</div>

### Organiser la salle

- Équipes de **3 à 5**, idéalement **mixtes** : au moins un profil ⚡ Électronique, un 💻 Software, un 🎨 Design.
- Le nœud abri **visible de tous**, LED face à la salle.
- Un mur libre pour afficher les canevas à la fin.

# 3. Le script, bloc par bloc

## Bloc 1 · Accroche (0:00-0:10, slides 1-4)

**Objectif :** créer une image mentale forte, et poser le problème : *l'information existe, mais n'arrive pas là où l'on décide.*

1. **Slide 1-2 (2 min).** Présentez le contrat : « Dans 2 h, vous aurez un sujet cadré et vous saurez exactement quoi livrer chaque semaine. »
2. **Slide 3 (4 min).** Lisez la scène lentement, lumière baissée si possible. Puis demandez :
    > « Levez la main si vous avez déjà attendu un bus sans savoir s'il arrivait. Qu'est-ce qui vous aurait aidé, à ce moment précis ? »

    Notez 3 réponses au tableau.
3. **Slide 4 (4 min).** Allumez le nœud : la LED s'éclaire. « Voilà le même abri, augmenté. » Reliez chaque puce aux réponses notées au tableau.

<div class="callout leaf" markdown>**Transition :** « Pour construire ça en un mois, il nous faut une méthode qui fasse travailler ensemble l'électronique, le logiciel et le design. »</div>

## Bloc 2 · La méthode (0:10-0:40, slides 5-16)

**Objectif :** faire comprendre les **6 maillons**, les **2 boucles**, les **5 questions**, toujours **sur les cas**.

| Slide | Durée | Message clé | Question-flash à la salle |
|---|---|---|---|
| 6 · Trois cultures | 2 min | il faut les trois à la fois | « Dans votre équipe, qui est quoi ? » |
| 7 · Simon | 3 min | on juge l'artefact sur son effet dehors | « Quel est l'environnement externe de l'abri ? » |
| 8 · Boucle terrain | 3 min | 6 maillons, check-list universelle | « Quel maillon oublie-t-on le plus souvent ? » (l'énergie) |
| 9 · Boucle × 2 cas | 4 min | même ossature, deux produits | « Où est le capteur de l'Assistant ? » (l'usager lui-même !) |
| 10-11 · Deux boucles | 5 min | la froide calibre la chaude | « Que serait un abri sans boucle froide ? » |
| 12 · 5 questions | 3 min | le « Où » est une donnée | « Un capteur à 3 m de haut : bonne idée ? » |
| 13 · Métiers | 2 min | un référent par colonne | — |
| 14 · Code / LLM | 3 min | le code calcule, le LLM verbalise | « Pourquoi ne pas laisser le LLM calculer l'horaire ? » |
| 15 · Trigger | 3 min | seuils + hystérésis | soufflez sur le SDS011 en direct |
| 16 · Énergie | 2 min | frugalité = robustesse | « Combien de Wh/jour pour votre idée ? » |

<div class="callout amber" markdown>**Gardez le rythme :** 30 minutes, c'est court. Si une question dérive vers la technique pure, notez-la sur un post-it « parking » et répondez-y pendant le bloc 5.</div>

## Bloc 3 · Le patron en direct (0:40-1:05, slides 17-23)

**Objectif :** prouver que **ça marche** et que **c'est reproductible**.

1. **Slide 18 · Architecture (3 min).** Montrez le dépôt à l'écran : `firmware/`, `backend/`, `spatial/`, `tests/`. « Tout est là, vous allez le cloner. »
2. **Slide 19 · Démo 1, boucle chaude (8 min).**
    - Soufflez sur le SDS011 : vert → orange.
    - Doigt sur le BME280 : pulsation.
    - Lancez `./demo.sh` : le bus approche, puis `GET /abris/ABRI-01/attente` renvoie l'ETA.
    - **Invitez un étudiant** à faire le geste lui-même.
3. **Slide 20 · Démo 2, Assistant (5 min).** Montrez la réponse **et** le JSON `faits` : « chaque chiffre est traçable ». Sans clé d'API, montrez `pytest -q` (3 tests verts).
4. **Slide 21 · Démo 3, heatmap (5 min).** Ouvrez `heatmap_lome.html`, basculez sur la couche « écart aux témoins », posez Q1-Q3.
5. **Slides 22-23 · Preuve et tests (4 min).** Insistez sur le **témoin** : « c'est ce qui transforme un gadget en argument pour un élu ».

## Bloc 4 · Le mois (1:05-1:20, slides 24-31)

**Objectif :** que chacun sache **quoi livrer, quand**, et **comment il sera évalué**.

- **Slide 25-26 (5 min).** Les 4 sprints et les 13 livrables. Distribuez le **guide étudiant** : « Ouvrez la page 3. Tout est là, avec un exemple et un piège par fiche. »
- **Slide 27 (2 min).** Le rythme de la semaine et la **règle des 48 h**.
- **Slide 28 (3 min).** La transposition : faites lire une ligne du tableau à voix haute par un étudiant.
- **Slides 29-31 (5 min).** Les pièges, les règles terrain, la grille. Insistez : **25 points** pour les deux boucles de bout en bout.

## Bloc 5 · À vous ! (1:20-1:50, slides 32-33)

**Objectif :** chaque équipe remplit son **canevas de transposition**.

| Temps | Étape | Ce que vous faites |
|---|---|---|
| 1:20-1:30 | **Humain** : usager, décision, environnement externe | Passez à chaque table : « Qui, concrètement, décide mieux grâce à vous ? » |
| 1:30-1:42 | **Boucle** : 6 maillons, chaude, froide | Cherchez la case **Action** vide ou « dashboard » : c'est le piège n°1. |
| 1:42-1:50 | **Preuve** : où, témoin, succès chiffré | « Avec quoi allez-vous comparer ? » |

<div class="callout navy" markdown>
**Les trois questions de l'animateur, à poser à chaque table :**

1. « Quel est ton **environnement externe** ? »
2. « Qui, concrètement, **décide mieux** grâce à toi ? »
3. « Dans un mois, **quel chiffre** prouvera que ça marche, et **comparé à quoi** ? »
</div>

## Bloc 6 · Flash restitution (1:50-2:00, slides 34-35)

- **1 minute par équipe**, chronomètre visible. Chaque équipe lit sa **phrase-projet** (slide 34).
- Vous répondez en **une** phrase : « validé » ou « précisez [le lieu / l'usager / le chiffre] ».
- Photo de chaque canevas → dans le dépôt de l'équipe (`docs/canevas.jpg`).
- Slide 35 : clôturez sur l'ambition. « Dans un mois, quelque part dans Lomé, quelqu'un décidera mieux grâce à vous. »

# 4. Accompagner le mois

## Les rituels de l'encadrant

| Quand | Rituel | Durée | Ce que vous vérifiez |
|---|---|---|---|
| Lundi | **Cap** : chaque équipe annonce le jalon visé | 5 min / équipe | un objectif par métier |
| Mercredi | **Passage terrain** : vous allez voir les capteurs **en place** | 10 min / équipe | emplacement, boîtier, sécurité |
| Vendredi | **Preuve** : démo de 5 min + fichier `docs/preuves/Jx.png` | 5 min / équipe | jalon franchi ou non, et pourquoi |

## Valider un jalon : la grille rapide

| Jalon | Validé si… | Pas encore si… |
|---|---|---|
| **J1** | une mesure **réelle** de leur capteur est dans **leur** base, capture à l'appui | les données viennent du patron, ou la mesure n'est pas dans la base |
| **J2** | courbe de 48 h sans trou inexpliqué, journal des pannes ≥ 3 entrées | « ça marchait hier » sans courbe |
| **J3** | un graphique qui répond à la question de L1, comparé au témoin, avec ses limites | dix graphiques et aucune réponse |
| **J4** | une autre équipe a relancé la démo seule, vidéo en ligne | « ça marche sur mon PC » |

<div class="callout amber" markdown>
**Équipe en retard ?** Réduisez le **périmètre**, jamais la **boucle** : un seul capteur, un seul site, mais les 6 maillons et les 2 boucles, **pour de vrai**. Rappelez la règle des 48 h : on simule le maillon bloquant et on avance.
</div>

## Les questions difficiles (et des réponses)

| Question d'étudiant | Piste de réponse |
|---|---|
| « On n'a pas de LoRa, on fait comment ? » | Wi-Fi, USB + `curl`, ou même une carte SD relevée chaque soir. Le maillon Transmission doit **exister**, pas être parfait. |
| « Pourquoi pas tout dans le cloud ? » | Frugalité et robustesse : la boucle chaude doit marcher **même sans Internet** (la LED décide localement). |
| « Le LLM, c'est obligatoire ? » | Non. C'est un **actionneur de langage** pour la boucle chaude. Le cœur, c'est la boucle et la preuve. |
| « Nos capteurs ne sont pas précis… » | Bien : dites-le dans les limites, calibrez-les côte à côte, et comparez à un témoin **avec le même capteur**. L'erreur s'annule en partie. |
| « On peut changer de sujet en S2 ? » | Seulement si le terrain contredit L1. Dans ce cas, on refait L1 et L2 en une demi-journée, pas plus. |

# 5. Ressources

| Ressource | Chemin dans le dépôt | Usage |
|---|---|---|
| Présentation (35 slides) | `atelier/presentation/Presentation_Atelier_2h.pdf` | projection pendant l'atelier |
| Guide étudiant (13 fiches) | `atelier/etudiants/Guide_Etudiant_Livrables.pdf` | à distribuer, référence du mois |
| Dossier technique | `docs/Dossier_Technique_Abri_Bus.pdf` | le patron complet : théorie, plans, code |
| Code du patron | `firmware/`, `backend/`, `spatial/`, `tests/` | démo, puis point de départ des équipes |
| Document d'origine | `docs/source/` | version initiale du dossier |
| Sources Markdown | `*.md` à côté de chaque PDF | à modifier, puis `python tools/build_docs.py` |

**Pour aller plus loin :** Herbert A. Simon, *The Sciences of the Artificial* (1969) · Mark Weiser, *The Computer for the 21st Century* (1991) · Tim Brown, *Change by Design* (2009) · Donella H. Meadows, *Thinking in Systems* (2008) · Radjou, Prabhu & Ahuja, *Jugaad Innovation* (2012) · Loïc Lauréote, *Penser l'Espace, Déployer le Réel*.
