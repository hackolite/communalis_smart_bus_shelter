<div class="cover" markdown>
<div class="kicker">Guide animateur · Atelier 2 heures</div>

# Animer « Un projet terrain en 1 mois »

## Déroulé minute par minute, script, matériel et plans B

Tout ce qu'il faut pour animer l'atelier de lancement, avec la méthode « Penser l'Espace, Déployer le Réel » et le patron **Abri Bus Intelligent + Assistant Citoyen**.

**Version sans matériel :** les étudiants n'ont que des ordinateurs et Internet. Le terrain (capteurs, passerelle, bus) est **simulé** à partir des données réelles d'Open-Meteo ; la méthode et le backend restent **identiques**.

<img src="assets/atelier_2h.svg" alt="Déroulé de l'atelier de 2 heures">

<div class="foot">Supports : presentation/Presentation_Atelier_2h.pdf · etudiants/Guide_Etudiant_Livrables.pdf · docs/Dossier_Technique_Abri_Bus.pdf</div>
</div>

# 1. L'atelier en un coup d'œil

**Intention :** en 2 heures, chaque équipe repart avec **une méthode** (6 maillons, 2 boucles), **un besoin clair** (ce qu'on a, ce qu'on n'a pas, ce qu'on simule), **un patron** qui marche sur un simple PC, **un sujet cadré** et **le premier jalon** dans son agenda.

| Horaire | Bloc | Slides | Ce que font les étudiants | Sortie attendue |
|---|---|---|---|---|
| 0:00-0:15 | **Accroche + le besoin** | 1-7 | réagissent à la scène de 7h40, découvrent ce qu'on a et ce qu'on simule | le problème posé, et « on peut le faire avec nos PC » |
| 0:15-0:40 | **La méthode** | 8-19 | répondent aux questions-flash | les 6 maillons, les 2 boucles, les 5 questions |
| 0:40-1:05 | **Le patron en direct** | 20-26 | regardent, puis cassent la démo | « ça marche vraiment, sur un PC, je peux le refaire » |
| 1:05-1:20 | **Le mois** | 27-34 | découvrent les livrables, posent leurs questions | le calendrier et la grille d'évaluation |
| 1:20-1:50 | **À vous !** | 35-36 | remplissent le canevas en équipe | un canevas rempli par équipe |
| 1:50-2:00 | **Flash restitution** | 37-38 | 1 minute par équipe | une phrase-projet validée |

<div class="callout amber" markdown>
**Si vous n'aviez qu'une phrase à faire retenir :** « Chaque semaine, quelque chose de **vrai** tourne, ce qui est **simulé** est **dit**, et on le **prouve** vendredi. »
</div>

# 2. Préparer (J-7 à J-0)

<div class="grid2" markdown>
<div markdown>
### Matériel

<div class="checklist" markdown>

- Vidéoprojecteur + PDF de la présentation (hors ligne)
- <span class="off">Un nœud abri monté : ESP32, SDS011, BME280, bandeau LED</span> (absent : remplacé par le simulateur)
- Un PC avec le dépôt cloné, le backend **et** le simulateur prêts
- Un **téléphone** pour afficher `/ecran` (la « LED virtuelle ») et `/driver`
- Les PC des étudiants : Python 3.10+ installé **avant** l'atelier (Windows ou Linux)
- Une rallonge multiprise ; un partage de connexion 4G de secours
- Guide étudiant : 1 imprimé par équipe (ou le PDF partagé)
- Canevas vierge en A3 (page « Ton canevas vierge ») : 1 par équipe
- Post-it de 3 couleurs, gros feutres, chronomètre visible

</div>
</div>
<div markdown>
### Tests techniques (J-1)

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q                          # 6 tests verts
cd backend
python ../data/make_demo_events.py
python -m http.server 8001 -d ../data &
uvicorn main:app --host 0.0.0.0 --port 8000   # terminal 1 (accessible au téléphone)
cd ..
# terminal 2 : 30 jours d'historique, puis le temps réel
python simulateur/simulateur.py --historique 30 --graine 42
python simulateur/simulateur.py --bus 3
python spatial/heatmap.py --db backend/lome.db
```

<p class="small">Ouvrez <strong>avant</strong> l'atelier : <code>localhost:8000/ecran?abri=ABRI-01</code> (sur le PC et sur le téléphone), <code>/docs</code> et <code>heatmap_lome.html</code>. Faites tourner l'installation sur **un PC d'étudiant sous Windows** : c'est là que ça casse.</p>
</div>
</div>

<div class="callout navy" markdown>
**Plan B systématique.** Si Internet tombe : `simulateur.py --hors-ligne` (météo synthétique), `demo.sh` (`curl` pur), `pytest -q` (météo et LLM simulés), et la heatmap est déjà générée. **Aucune démo ne doit dépendre du Wi-Fi.** Filmez la démo la veille (30 s : terminal + écran qui change de couleur) : c'est votre vidéo de secours.
</div>

### Organiser la salle

- Équipes de **3 à 5**, idéalement **mixtes** : au moins un 🛰️ Terrain virtuel (<span class="off">⚡ Électronique</span>), un 💻 Software, un 🎨 Design. **Au moins un PC qui marche par équipe.**
- L'écran `/ecran` projeté ou sur un téléphone **visible de tous**, en grand.
- Un mur libre pour afficher les canevas à la fin.

# 3. Le script, bloc par bloc

## Bloc 1 · Accroche et besoin (0:00-0:15, slides 1-7)

**Objectif :** créer une image mentale forte, poser le problème (*l'information existe, mais n'arrive pas là où l'on décide*), puis dire **franchement** avec quoi on va travailler.

1. **Slide 1-2 (2 min).** Présentez le contrat : « Dans 2 h, vous aurez un sujet cadré et vous saurez exactement quoi livrer chaque semaine. »
2. **Slide 3 (3 min).** Lisez la scène lentement, lumière baissée si possible. Puis demandez :
    > « Levez la main si vous avez déjà attendu un bus sans savoir s'il arrivait. Qu'est-ce qui vous aurait aidé, à ce moment précis ? »

    Notez 3 réponses au tableau.
3. **Slide 4 (2 min).** <span class="off">Allumez le nœud.</span> Montrez l'écran `/ecran` sur le téléphone : « Voilà le même abri, augmenté. » Reliez chaque puce aux réponses notées au tableau.
4. **Slide 5 · Le mobilier à développer (2 min).** Montrez la photo : « Voilà l'objet que le mois construit. » Parcourez les 6 pastilles et rattachez chacune à un maillon (toit solaire = Énergie, boîtiers = Capteur, afficheur = Action). Précisez que c'est un **visuel d'intention**, pas un abri existant, et qu'en atelier l'afficheur devient `/ecran`.
5. **Slide 6 · Le besoin (3 min).** Lisez les trois colonnes. Soyez **direct** : « Nous n'avons ni capteurs, ni passerelle, ni bus équipés. Nous avons des PC, Internet et Open-Meteo. C'est suffisant pour construire et prouver **toute** la boucle. » Lisez la mission à voix haute.
6. **Slide 7 · Maillons remplacés (3 min).** Faites remarquer que **Modèle** et **Trigger** ne changent pas, et que le backend ne voit pas la différence. Insistez sur l'**étiquette** `capteur_virtuel` : « on ne ment jamais sur la source ».

<div class="callout leaf" markdown>**Transition :** « Pour construire ça en un mois, il nous faut une méthode qui fasse travailler ensemble le terrain, le logiciel et le design. »</div>

## Bloc 2 · La méthode (0:15-0:40, slides 8-19)

**Objectif :** faire comprendre les **6 maillons**, les **2 boucles**, les **5 questions**, toujours **sur les cas**.

| Slide | Durée | Message clé | Question-flash à la salle |
|---|---|---|---|
| 9 · Trois cultures | 2 min | il faut les trois à la fois | « Dans votre équipe, qui est quoi ? » |
| 10 · Simon | 2 min | on juge l'artefact sur son effet dehors | « Quel est l'environnement externe de l'abri ? » |
| 11 · Boucle terrain | 3 min | 6 maillons, check-list universelle | « Quel maillon oublie-t-on le plus souvent ? » (l'énergie) |
| 12 · Boucle × 2 cas | 3 min | même ossature ; le gris = absent, pas oublié | « Où est le capteur de l'Assistant ? » (l'usager lui-même !) |
| 13-14 · Deux boucles | 4 min | la froide calibre la chaude | « Que serait un abri sans boucle froide ? » |
| 15 · 5 questions | 3 min | le « Où » est une donnée, même pour Open-Meteo | « Open-Meteo voit-il l'ombre de l'abri ? » (non : maille de km) |
| 16 · Métiers | 2 min | un référent par colonne, 🛰️ remplace ⚡ | — |
| 17 · Code / LLM | 2 min | le code calcule, le LLM verbalise | « Pourquoi ne pas laisser le LLM calculer l'horaire ? » |
| 18 · Trigger | 2 min | seuils + hystérésis | lancez `--pm25 45` : l'écran passe à l'orange |
| 19 · Énergie | 2 min | sur PC, l'énergie = délestages + quotas | « Que perd votre système si le courant coupe 1 h ? » |

<div class="callout amber" markdown>**Gardez le rythme :** 25 minutes, c'est court. Si une question dérive vers la technique pure, notez-la sur un post-it « parking » et répondez-y pendant le bloc 5.</div>

## Bloc 3 · Le patron en direct (0:40-1:05, slides 20-26)

**Objectif :** prouver que **ça marche sur un simple PC** et que **c'est reproductible**.

1. **Slide 21 · Architecture (3 min).** Montrez le dépôt à l'écran : `simulateur/`, `backend/`, `spatial/`, `tests/`. Montrez les boîtes grises : « le jour où le matériel arrive, on les branche ; rien d'autre ne change. » Puis ouvrez `simulateur/simulateur.py` et montrez les hypothèses **écrites** en haut du fichier.
2. **Slide 22 · Démo 1, boucle chaude (8 min).**
    - Lancez `python simulateur/simulateur.py --bus 3` : les trames et les bus défilent, l'écran `/ecran` s'allume.
    - <span class="off">Soufflez sur le SDS011</span> Relancez avec `--pm25 45` : vert → orange.
    - <span class="off">Doigt sur le BME280</span> `--plus-chaud 8` : pulsation.
    - `--pluie 8` : les bus ralentissent, l'ETA s'allonge. `GET /abris/ABRI-01/attente` le montre.
    - Coupez le backend (Ctrl+C) 20 s, puis relancez-le : « messages mis en tampon », puis « messages renvoyés ». **C'est le maillon Énergie.**
    - **Invitez un étudiant** à taper la commande lui-même ; un autre ouvre `/driver` sur son téléphone et **devient un bus** (le GPS du navigateur exige HTTPS : préparez un tunnel la veille).
3. **Slide 23 · Démo 2, Assistant (5 min).** Montrez la réponse **et** le JSON `faits` : « chaque chiffre est traçable ». Sans clé d'API, montrez `pytest -q` (6 tests verts).
4. **Slide 24 · Démo 3, heatmap (5 min).** Ouvrez `heatmap_lome.html` (générée depuis la base, titrée « capteurs virtuels »), basculez sur la couche « écart aux témoins », posez Q1-Q3.
5. **Slides 25-26 · Preuve et tests (4 min).** Le simulateur cache **−1,8 °C à 14h** : montrez que la requête SQL le retrouve. Puis le message clé : « on ne prouve pas que le toit rafraîchit, on prouve que la chaîne sait le mesurer ; et on répond à une vraie question avec l'historique Open-Meteo ».

## Bloc 4 · Le mois (1:05-1:20, slides 27-34)

**Objectif :** que chacun sache **quoi livrer, quand**, et **comment il sera évalué**.

- **Slides 28-29 (5 min).** Les 4 sprints et les 13 livrables. Montrez L5 et L6 **grisés et remplacés** (flux + budget d'appels, capteur virtuel honnête). Distribuez le **guide étudiant** : « Ouvrez la section 0, *Le besoin, en clair*. Tout est là, avec un exemple et un piège par fiche. »
- **Slide 30 (2 min).** Le rythme de la semaine et la **règle des 48 h**. Le terrain ne disparaît pas : le matin, on va **voir** les vrais arrêts et **parler** aux usagers.
- **Slide 31 (3 min).** La transposition : faites lire une ligne du tableau à voix haute, en insistant sur la colonne « sans matériel ».
- **Slides 32-34 (5 min).** Les pièges (le n°7 : faire passer le simulé pour du réel), les règles, la grille. Insistez : **25 points** pour les deux boucles de bout en bout, **20** pour des données honnêtes.

## Bloc 5 · À vous ! (1:20-1:50, slides 35-36)

**Objectif :** chaque équipe remplit son **canevas de transposition**.

| Temps | Étape | Ce que vous faites |
|---|---|---|
| 1:20-1:30 | **Humain** : usager, décision, environnement externe | Passez à chaque table : « Qui, concrètement, décide mieux grâce à vous ? » |
| 1:30-1:42 | **Boucle** : 6 maillons, chaude, froide, et le **jumeau simulé** de chaque maillon matériel | Cherchez la case **Action** vide ou « dashboard » : c'est le piège n°1. « Quelle donnée Open-Meteo remplace votre capteur ? » |
| 1:42-1:50 | **Preuve** : où, témoin, vérité à retrouver, succès chiffré | « Avec quoi allez-vous comparer ? Qu'est-ce qui sera réel ? » |

<div class="callout navy" markdown>
**Les trois questions de l'animateur, à poser à chaque table :**

1. « Quel est ton **environnement externe** ? »
2. « Qui, concrètement, **décide mieux** grâce à toi ? »
3. « Dans un mois, **quel chiffre** prouvera que ça marche, **comparé à quoi**, et est-il **réel** ou **simulé** ? »
</div>

## Bloc 6 · Flash restitution (1:50-2:00, slides 37-38)

- **1 minute par équipe**, chronomètre visible. Chaque équipe lit sa **phrase-projet** (slide 37) et dit ce qui sera **réel** et ce qui sera **simulé**.
- Vous répondez en **une** phrase : « validé » ou « précisez [le lieu / l'usager / le chiffre] ».
- Photo de chaque canevas → dans le dépôt de l'équipe (`docs/canevas.jpg`).
- Slide 38 : clôturez sur l'ambition. « Dans un mois, quelque part dans Lomé, quelqu'un décidera mieux grâce à vous. »

# 4. Accompagner le mois

## Les rituels de l'encadrant

| Quand | Rituel | Durée | Ce que vous vérifiez |
|---|---|---|---|
| Lundi | **Cap** : chaque équipe annonce le jalon visé | 5 min / équipe | un objectif par métier |
| Mercredi | **Passage machine** : <span class="off">capteurs en place</span> le simulateur tourne-t-il encore ? que contient le tampon ? | 10 min / équipe | trames qui arrivent, journal des pannes, étiquettes `source` |
| Vendredi | **Preuve** : démo de 5 min + fichier `docs/preuves/Jx.png` | 5 min / équipe | jalon franchi ou non, et pourquoi |

## Valider un jalon : la grille rapide

| Jalon | Validé si… | Pas encore si… |
|---|---|---|
| **J1** | une trame de **leur** capteur virtuel (coordonnées de **leur** lieu, données Open-Meteo) est dans **leur** base, étiquetée `capteur_virtuel`, et un bus apparaît dans `/attente` | les données viennent du patron tel quel (mêmes abris, mêmes coordonnées), ou rien n'est dans la base |
| **J2** | courbe de 48 h sans trou inexpliqué, au moins une coupure rattrapée par le tampon, journal des pannes ≥ 3 entrées | « ça marchait hier » sans courbe |
| **J3** | la vérité du simulateur est retrouvée **et** un graphique répond à la question réelle de L1, avec ses limites | dix graphiques et aucune réponse, ou un résultat simulé présenté comme réel |
| **J4** | une autre équipe a relancé la démo seule, vidéo en ligne | « ça marche sur mon PC » |

<div class="callout amber" markdown>
**Équipe en retard ?** Réduisez le **périmètre**, jamais la **boucle** : un seul abri, une seule donnée, mais les 6 maillons et les 2 boucles, **de bout en bout**. Rappelez la règle des 48 h : on simplifie le maillon bloquant (`--hors-ligne`, `curl`) et on avance.
</div>

## Les questions difficiles (et des réponses)

| Question d'étudiant | Piste de réponse |
|---|---|
| « Sans capteurs, ce n'est pas un vrai projet terrain ? » | Le terrain, ce sont l'**usager** et la **décision** : ils sont réels (interviews à un vrai arrêt). Les données Open-Meteo sont réelles. Seuls les capteurs sont simulés, et **on le dit**. Le jour où le matériel arrive, la chaîne est prête. |
| « À quoi sert de retrouver un effet qu'on a nous-mêmes injecté ? » | C'est un **test de la chaîne** : si l'analyse ne retrouve pas −1,8 °C quand on le connaît, elle ne trouvera rien de juste avec de vraies mesures. Pour la vraie question, il y a l'historique Open-Meteo. |
| « Open-Meteo, c'est fiable à Lomé ? » | C'est un **modèle** sur une maille de plusieurs km (≈ 40 km pour l'air) : bon pour la tendance de la ville, aveugle à l'ombre d'un abri. Comparez-le à une station réelle si vous en trouvez une, et écrivez-le dans la fiche L6. |
| « Internet coupe tout le temps… » | Tant mieux : c'est le maillon Énergie/Transmission **pour de vrai**. Le tampon rattrape, `--hors-ligne` dépanne ; notez chaque coupure dans L7. |
| « <span class="off">On n'a pas de LoRa</span>, on fait comment ? » | Le simulateur **est** la passerelle : même JSON, même clé, en HTTPS. Le maillon Transmission doit **exister**, pas être parfait. |
| « Le LLM, c'est obligatoire ? » | Non. C'est un **actionneur de langage** pour la boucle chaude. Le cœur, c'est la boucle et la preuve. |
| « On peut changer de sujet en S2 ? » | Seulement si le terrain contredit L1. Dans ce cas, on refait L1 et L2 en une demi-journée, pas plus. |

# 5. Ressources

| Ressource | Chemin dans le dépôt | Usage |
|---|---|---|
| Présentation (38 slides) | `atelier/presentation/Presentation_Atelier_2h.pdf` | projection pendant l'atelier |
| Guide étudiant (13 fiches) | `atelier/etudiants/Guide_Etudiant_Livrables.pdf` | à distribuer, référence du mois |
| Dossier technique | `docs/Dossier_Technique_Abri_Bus.pdf` | le patron complet : théorie, plans, code |
| Code du patron | `simulateur/`, `backend/`, `spatial/`, `tests/` (<span class="off">`firmware/`</span> pour plus tard) | démo, puis point de départ des équipes |
| Terrain virtuel | `simulateur/simulateur.py` (hypothèses et « vérité » en haut du fichier) | capteurs, passerelle et bus simulés |
| Document d'origine | `docs/source/` | version initiale du dossier |
| Sources Markdown | `*.md` à côté de chaque PDF | à modifier, puis `python tools/build_docs.py` |

**Pour aller plus loin :** Herbert A. Simon, *The Sciences of the Artificial* (1969) · Mark Weiser, *The Computer for the 21st Century* (1991) · Tim Brown, *Change by Design* (2009) · Donella H. Meadows, *Thinking in Systems* (2008) · Radjou, Prabhu & Ahuja, *Jugaad Innovation* (2012) · Loïc Lauréote, *Penser l'Espace, Déployer le Réel*.
