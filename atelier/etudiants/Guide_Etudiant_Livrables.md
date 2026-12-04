<div class="cover" markdown>
<div class="kicker">Guide étudiant · Bootcamp de Lomé</div>

# Ton projet terrain en 1 mois

## Les 13 livrables expliqués simplement : pourquoi, quoi, comment, quand, où

Ce guide est ta **boussole**. Chaque livrable tient sur une fiche, avec un exemple tiré de l'**Abri Bus Intelligent** et le piège classique à éviter.
Pas besoin de tout comprendre aujourd'hui : il suffit d'ouvrir la **bonne fiche** au **bon moment**.

<img src="../assets/mois_4_sprints.svg" alt="Un mois, quatre sprints, quatre jalons">

<div class="foot">Méthode « Penser l'Espace, Déployer le Réel » (Loïc Lauréote) · Patron : dépôt communalis_smart_bus_shelter</div>
</div>

# Sommaire

<div class="toc" markdown>

- **1. Ton mois en une page**
    - Comment lire une fiche
    - Les mots à connaître
- **2. Semaine 1 : cadrer et brancher**
    - L1 Canevas · L2 Matrice boucle
    - L3 Rôles · L4 Dépôt Git
    - Jalon J1
- **3. Semaine 2 : adapter et fiabiliser**
    - L5 Câblage + énergie · L6 Boîtier
    - L7 Journal des pannes
    - Jalon J2
- **4. Semaine 3 : collecter et analyser**
    - L8 Plan d'expérience · L9 Données
    - L10 Carte, graphique et limites
    - Jalon J3
- **5. Semaine 4 : valider et convaincre**
    - L11 Retours usagers · L12 Démo + vidéo
    - L13 Soutenance
    - Jalon J4
- **6. Boîte à outils**
    - Le dépôt type
    - La grille d'évaluation
    - « Je suis bloqué ! »
    - Les règles du terrain
    - Ton canevas vierge

</div>

<div class="callout amber" markdown>
**La seule règle à retenir si tu ne lis rien d'autre :** chaque vendredi, ton équipe **montre une preuve** (une capture, un log, un fichier, une photo), jamais une promesse. Un projet qui avance, c'est un projet qui **montre** quelque chose de vrai chaque semaine.
</div>

# 1. Ton mois en une page

Ton projet suit **une seule idée** : une boucle qui part du réel et qui revient au réel.

<div class="chain" markdown>
<div><b>Énergie</b>de quoi vit-il ?</div>
<div><b>Capteur</b>que mesure-t-on ?</div>
<div><b>Transmission</b>comment ça voyage ?</div>
<div><b>Modèle</b>que calcule-t-on ?</div>
<div><b>Trigger</b>quand agit-on ?</div>
<div><b>Action</b>que change-t-on ?</div>
</div>

Cette boucle tourne à **deux vitesses** :

- <span class="tag hot">CHAUDE</span> en **secondes**, elle aide quelqu'un **maintenant** (« la LED passe à l'orange : évitez d'attendre ici »);
- <span class="tag cold">FROIDE</span> en **jours**, elle aide à **décider pour demain** (« l'abri végétalisé est 2 °C plus frais : on en construit d'autres »).

Le mois se découpe en **4 sprints d'une semaine**. Chaque sprint se termine par un **jalon** : on ne passe à la suite que si le jalon est franchi.

| Semaine | Thème | Tes livrables | Le jalon du vendredi |
|---|---|---|---|
| **S1** | Cadrer & brancher | L1 Canevas · L2 Matrice boucle · L3 Rôles · L4 Dépôt Git | **J1** une mesure réelle de ton capteur est dans ta base |
| **S2** | Adapter & fiabiliser | L5 Câblage + énergie · L6 Boîtier · L7 Journal des pannes | **J2** 48 h de fonctionnement sans intervention |
| **S3** | Collecter & analyser | L8 Plan d'expérience · L9 Données ≥ 5 jours · L10 Carte + limites | **J3** l'analyse répond à ta question |
| **S4** | Valider & convaincre | L11 Retours usagers · L12 Démo + vidéo · L13 Soutenance | **J4** la démo se rejoue sans toi |

## Comment lire une fiche

Chaque livrable a sa fiche, toujours construite de la même façon :

| Ligne | Ce qu'elle te dit |
|---|---|
| **Pourquoi** | À quoi ça sert *vraiment*. Si tu ne sais pas pourquoi tu le fais, tu le feras mal. |
| **Quoi** | Ce que tu dois produire, concrètement (un fichier, une photo, un tableau…). |
| **Comment** | Les étapes, dans l'ordre. Suis-les, même si ça te paraît simple. |
| **Quand** | Le moment de la semaine et le temps à y consacrer. |
| **Où** | Où ça se passe sur le **terrain**, et où ça se range dans le **dépôt Git**. |
| **Exemple** | Ce que l'équipe de l'Abri Bus a fait. Inspire-toi, ne copie pas. |

En bas de chaque fiche, une bande verte **« C'est fini quand… »** te dit quand tu peux passer à la suite, et une bande orange **« Piège »** te signale l'erreur que tout le monde fait.

## Les mots à connaître

| Mot | En une phrase | Sur l'abri bus |
|---|---|---|
| **Usager** | La personne qui décide mieux grâce à ton projet. | La personne qui attend le bus. |
| **Environnement externe** | Tout ce qui, dehors, agit sur ton artefact et son usager (chaleur, poussière, foule, coupures). | 36 °C, Harmattan, pluie, femme enceinte. |
| **Capteur** | Ce qui transforme le réel en nombre. | SDS011 (PM2.5), BME280 (T, HR). |
| **Trigger** | La règle qui décide *quand* agir. | PM2.5 > 35 → orange. |
| **Action / Actionneur** | Ce qui change dans le monde. | Couleur de la LED, message. |
| **Boucle chaude** | Mesure → décision immédiate (secondes). | « Bus dans 6 min, pluie dans 20 min. » |
| **Boucle froide** | Historique → décision long terme (jours, saisons). | Carte de chaleur, effet du toit végétal. |
| **Témoin** | Le point de comparaison « sans ton intervention ». | Un abri **non** végétalisé, dans la même rue. |
| **Duty-cycle** | Allumer un composant seulement une partie du temps, pour économiser l'énergie. | SDS011 allumé 30 s par minute. |
| **Jalon** | La preuve à montrer en fin de semaine. | J1 : une mesure réelle dans la base. |
| **Patron** | Un projet complet qui marche déjà, à transposer. | Ce dépôt ! |

# 2. Semaine 1 : cadrer et brancher

<div class="callout navy" markdown>
**L'objectif de la semaine :** savoir **pour qui** et **pour quoi** on travaille, et faire passer **une vraie mesure** du capteur jusqu'à la base. Moche, lente, fragile : peu importe. **Elle doit passer.**
</div>

<div class="card" markdown>
<div class="card-head"><h3>L1 · Le canevas de situation</h3><span class="when">S1 · lundi · 2 h</span></div>

| | |
|---|---|
| **Pourquoi** | Pour partir d'un **humain situé**, et pas d'une technologie. C'est la boussole de tout le mois : chaque choix technique devra s'y rattacher. |
| **Quoi** | Une page qui répond à : qui est l'usager ? Quelle décision veut-on améliorer ? Où exactement ? Quand ? Quel environnement externe ? Quelle question froide ? Quel témoin ? |
| **Comment** | 1. Va **sur le terrain** 30 min et observe (photos, notes). 2. Remplis le canevas vierge (fin du guide) en équipe. 3. Écris ta **phrase-projet** : « À [lieu], [usager] décide mieux de [décision] parce que… ». 4. Fais-la valider par l'encadrant. |
| **Quand** | Lundi de la semaine 1. On y revient si le terrain contredit nos hypothèses. |
| **Où** | Terrain : le lieu réel de ton projet. Dépôt : `docs/canevas.md` (+ `docs/canevas.jpg`, photo du papier). |
| **Exemple** | « À l'arrêt Campus Université, les usagers vulnérables décident mieux s'ils attendent ou s'abritent, parce que l'abri mesure PM2.5 et chaleur et affiche une couleur. Dans un mois, on prouvera −2 °C sous l'abri végétalisé par rapport au témoin. » |

<div class="done" markdown>**C'est fini quand…** ta phrase-projet tient en 2 lignes, contient un **lieu précis**, un **usager précis** et un **effet chiffrable**, et l'encadrant a dit « go ».</div>
<div class="trap" markdown>**Piège :** écrire « améliorer la ville » ou « aider les gens ». Trop flou : personne ne peut mesurer ça en un mois.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L2 · La matrice boucle</h3><span class="when">S1 · lundi-mardi · 1 h 30</span></div>

| | |
|---|---|
| **Pourquoi** | Pour **n'oublier aucun maillon**. Un maillon oublié (souvent l'énergie ou l'action) = un système qui ne tient pas dehors. |
| **Quoi** | Un tableau de 6 lignes (Énergie, Capteur, Transmission, Modèle, Trigger, Action) × 2 colonnes (boucle **chaude**, boucle **froide**), rempli pour **ton** projet. |
| **Comment** | 1. Copie la matrice de l'abri (dossier technique, section 3). 2. Remplace chaque case par ton cas. 3. Entoure en rouge les cases dont tu n'es **pas sûr** : ce sont tes risques. 4. Pour chaque case rouge, écris un **plan B** (simulation, autre capteur…). |
| **Quand** | Lundi après-midi, puis mise à jour chaque vendredi. |
| **Où** | Dépôt : `docs/matrice_boucle.md`. |
| **Exemple** | Trigger chaud : « PM2.5 > 35 µg/m³ → ORANGE ». Trigger froid : « chaque nuit, calcul de l'écart végétalisé − témoin ». Case rouge : « LoRa à 800 m ? Plan B : Wi-Fi du kiosque voisin ». |

<div class="done" markdown>**C'est fini quand…** les 12 cases sont remplies, et chaque case rouge a son plan B.</div>
<div class="trap" markdown>**Piège :** laisser la ligne **Action** vide ou écrire « afficher sur un dashboard ». Un dashboard que personne ne regarde ne change aucune décision.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L3 · La carte des rôles</h3><span class="when">S1 · lundi · 30 min</span></div>

| | |
|---|---|
| **Pourquoi** | Pour que **trois cultures** (Électronique, Software, Design) travaillent sur la même boucle, sans que tout repose sur une seule personne. |
| **Quoi** | Qui est **référent** de chaque métier, qui est **binôme**, et qui fait quoi cette semaine. Plus une règle de décision (« en cas de désaccord, on… »). |
| **Comment** | 1. Chacun dit ce qu'il **sait faire** et ce qu'il **veut apprendre**. 2. Un référent par colonne : ⚡ Électronique, 💻 Software, 🎨 Design. 3. Chaque référent a un binôme qui apprend avec lui. 4. On choisit un « gardien du jalon » qui vérifie la preuve du vendredi. |
| **Quand** | Lundi de la semaine 1. On révise si quelqu'un est bloqué. |
| **Où** | Dépôt : `docs/roles.md` (et dans le `README.md`). |
| **Exemple** | ⚡ Afi : câblage, énergie, boîtier. 💻 Kodjo : firmware, API, base. 🎨 Mawuli : couleurs LED, emplacement, interviews d'usagers. Gardienne du jalon : Afi. |

<div class="done" markdown>**C'est fini quand…** chaque métier a un référent **et** un binôme, et toute l'équipe sait qui valide le jalon.</div>
<div class="trap" markdown>**Piège :** le « Design » réduit à faire les slides à la fin. Le designer décide **où** on pose le capteur et **comment** l'usager comprend l'action : dès le lundi.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L4 · Le dépôt Git et son README</h3><span class="when">S1 · mardi · 1 h</span></div>

| | |
|---|---|
| **Pourquoi** | Pour que **tout** le projet (code, données, photos, décisions) soit au même endroit, **daté**, et rejouable par quelqu'un d'autre. C'est ta mémoire, et ta preuve. |
| **Quoi** | Un dépôt avec la même organisation que le patron (`firmware/`, `backend/`, `data/`, `docs/`…) et un `README.md` qui dit : quoi, pour qui, comment lancer. |
| **Comment** | 1. Crée le dépôt (une personne), invite les autres. 2. Copie l'arborescence du patron (section « Le dépôt type »). 3. Écris le README en 10 lignes. 4. Règle d'équipe : **un commit chaque soir**, avec un message clair. |
| **Quand** | Mardi de la semaine 1, puis tous les jours. |
| **Où** | GitHub (ou équivalent). Lien dans `docs/roles.md`. |
| **Exemple** | `git commit -m "firmware: lecture SDS011 toutes les 60 s"` plutôt que `git commit -m "update"`. |

<div class="done" markdown>**C'est fini quand…** un camarade d'une autre équipe peut cloner le dépôt et comprendre en 2 minutes ce que vous faites.</div>
<div class="trap" markdown>**Piège :** garder le code sur une clé USB ou un seul PC « jusqu'à ce qu'il marche ». Le jour où le PC tombe en panne, tout disparaît.</div>
</div>

<div class="jalon" markdown>

## Jalon J1 : une mesure réelle dans ta base

<div class="callout leaf" markdown>
**Le test :** ton capteur, **sur ton terrain** (ou au moins dehors), envoie une valeur qui arrive dans **ta** base de données, et tu peux la montrer avec une requête SQL ou une capture de l'API.
</div>

<div class="checklist" markdown>

- Le canevas (L1) est validé et la phrase-projet est affichée dans le README.
- La matrice boucle (L2) est remplie, avec les risques en rouge.
- Les rôles (L3) sont attribués.
- Le dépôt (L4) existe et toute l'équipe a commité au moins une fois.
- **Une** mesure réelle est dans la base : capture de `SELECT * FROM mesures_environnement ORDER BY horodatage DESC LIMIT 5;` dans `docs/preuves/J1.png`.

</div>

</div>

<div class="callout amber" markdown>
**Astuce de la semaine :** si ta radio (LoRa, Wi-Fi) ne marche pas encore, branche le capteur en USB et envoie la mesure avec `curl` depuis le PC : la **chaîne** est prouvée, tu amélioreras le maillon ensuite. Regarde `backend/demo.sh` dans le patron.
</div>

# 3. Semaine 2 : adapter et fiabiliser

<div class="callout navy" markdown>
**L'objectif de la semaine :** que ton système **tienne dehors tout seul pendant 48 h**. C'est la semaine où la physique te rattrape : chaleur, poussière, batterie, faux contacts. Bonne nouvelle : chaque panne notée est une connaissance gagnée.
</div>

<div class="card" markdown>
<div class="card-head"><h3>L5 · Le câblage et le budget énergie</h3><span class="when">S2 · lundi-mardi · 3 h</span></div>

| | |
|---|---|
| **Pourquoi** | Pour savoir **combien de temps** ton système vit sans toi, et pour que quelqu'un d'autre puisse le **refaire** à l'identique. |
| **Quoi** | 1) Un **schéma de câblage** (photo annotée ou Fritzing), avec chaque broche. 2) Un **tableau d'énergie** : composant, courant, temps allumé, Wh/jour, et l'autonomie qui en découle. |
| **Comment** | 1. Dessine le schéma **avant** de souder. 2. Pour chaque composant, note le courant (fiche technique, ou mieux : mesure au multimètre). 3. Multiplie : tension × courant × heures allumé = Wh/jour. 4. Compare à ta batterie et à ton panneau. 5. Si ça ne tient pas : **duty-cycle**, LED moins fortes, mesure moins fréquente. |
| **Quand** | Début de semaine 2, avant de fermer le boîtier. |
| **Où** | Atelier / table d'électronique. Dépôt : `hardware/cablage.png` et `docs/energie.md`. |
| **Exemple** | SDS011 : 70 mA × 5 V, allumé 50 % du temps ≈ 4,2 Wh/jour. LED plafonnées ≈ 15 Wh/jour. Total ≈ 30-40 Wh/jour → panneau 20 W + LiFePO4 12 V 6 Ah. |

<div class="done" markdown>**C'est fini quand…** tu peux répondre en une phrase à : « combien de jours sans soleil ton système tient-il ? ».</div>
<div class="trap" markdown>**Piège :** oublier que l'ESP32 consomme **même quand il ne fait rien**, ou que la LED à fond blanc est le plus gros consommateur.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L6 · Le boîtier protégé</h3><span class="when">S2 · mardi-mercredi · 3 h</span></div>

| | |
|---|---|
| **Pourquoi** | Dehors, il y a la **pluie**, la **poussière** de l'Harmattan, le **soleil** et les **curieux**. Un capteur mal protégé meurt, ou pire, mesure n'importe quoi. |
| **Quoi** | Un boîtier étanche (type IP65) avec : l'électronique à l'abri, le capteur de T° **ventilé et à l'ombre**, l'entrée d'air du SDS011 orientée vers le bas, les câbles fixés. Plus des photos. |
| **Comment** | 1. Choisis l'**emplacement** avec le designer : hauteur 1,5-2 m (respiration), à l'ombre. 2. Perce en bas (jamais en haut : l'eau). 3. Fais un abri anti-rayonnement pour le BME280 (assiettes plastiques empilées). 4. Fixe tout (colliers, vis). 5. Teste au jet d'eau… sans l'électronique d'abord ! |
| **Quand** | Semaine 2, après L5. |
| **Où** | Atelier, puis le **lieu réel** (avec l'accord du propriétaire du mobilier). Dépôt : `docs/boitier/` (photos + 5 lignes d'explication). |
| **Exemple** | Boîtier IP65 sous le toit de l'abri, BME280 dans un abri à coupelles, SDS011 aspirant par le bas, presse-étoupes pour les câbles. |

<div class="done" markdown>**C'est fini quand…** le boîtier a survécu à un arrosage et à une demi-journée de soleil, et la T° mesurée n'est pas 10 °C au-dessus d'Open-Meteo.</div>
<div class="trap" markdown>**Piège :** mettre le capteur de température **dans** le boîtier fermé, au soleil. Il mesure alors… la chaleur de son propre boîtier.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L7 · Le journal des pannes et le test 48 h</h3><span class="when">S2 · toute la semaine</span></div>

| | |
|---|---|
| **Pourquoi** | Parce que **tout** tombe en panne dehors, et que la seule façon de progresser est de noter **quoi, quand, pourquoi, comment on a réparé**. C'est aussi ce qui impressionne le plus un jury. |
| **Quoi** | Un fichier où chaque ligne = une panne : date/heure, symptôme, cause trouvée, correction, temps perdu. Plus la **preuve du test de 48 h** (courbe des mesures sans trou). |
| **Comment** | 1. Ouvre le fichier dès lundi. 2. Chaque panne, même « bête », y va. 3. Mercredi soir : lance le test **48 h sans toucher**. 4. Vendredi : trace les mesures dans le temps et repère les trous. |
| **Quand** | Toute la semaine 2 ; test de 48 h du mercredi soir au vendredi soir. |
| **Où** | Terrain réel. Dépôt : `docs/journal_pannes.md` + `docs/preuves/J2.png`. |
| **Exemple** | « Mar. 14h20 · LED figée en rouge · le 3,3 V de l'ESP32 ne pilote pas bien les WS2812B · ajout d'un 74AHCT125 (convertisseur de niveau) · 2 h perdues. » |

<div class="done" markdown>**C'est fini quand…** la courbe des 48 h n'a pas de trou de plus de 10 minutes, ou chaque trou est **expliqué** dans le journal.</div>
<div class="trap" markdown>**Piège :** réparer sans noter. Une semaine plus tard, la même panne revient, et personne ne se souvient de la solution.</div>
</div>

<div class="jalon" markdown>

## Jalon J2 : 48 h sans intervention

<div class="checklist" markdown>

- Le schéma de câblage et le budget énergie (L5) sont dans le dépôt.
- Le boîtier (L6) est installé sur le terrain, photos à l'appui.
- Le journal des pannes (L7) a au moins 3 entrées (si tu n'en as pas, tu n'as pas assez testé !).
- La courbe des 48 h est dans `docs/preuves/J2.png`.
- **Bonus :** ton API reçoit aussi une source externe (Open-Meteo, par exemple) pour comparer.

</div>

</div>

# 4. Semaine 3 : collecter et analyser

<div class="callout navy" markdown>
**L'objectif de la semaine :** passer de « ça marche » à « **on sait quelque chose** ». C'est la semaine de la **boucle froide** : on accumule des données honnêtes, on les compare à un témoin, et on répond à la question posée en L1.
</div>

<div class="card" markdown>
<div class="card-head"><h3>L8 · Le plan d'expérience (avec témoin)</h3><span class="when">S3 · lundi · 1 h 30</span></div>

| | |
|---|---|
| **Pourquoi** | Une mesure seule ne prouve rien. « Il fait 31 °C sous l'abri » ne dit pas si le toit végétal **aide**. Il faut **comparer** à un point sans intervention : le **témoin**. |
| **Quoi** | Une page qui dit : la question, l'hypothèse, le site **intervention** et le site **témoin** (coordonnées GPS + hauteur), la durée, la fréquence, la comparaison prévue, et ce qui pourrait fausser le résultat. |
| **Comment** | 1. Reprends la question froide de L1. 2. Choisis un témoin **le plus semblable possible** (même rue, même exposition). 3. Si possible, mets d'abord les deux capteurs **côte à côte** 1 jour pour vérifier qu'ils mesurent pareil (calibration croisée). 4. Puis sépare-les et laisse tourner **≥ 5 jours**. |
| **Quand** | Lundi de la semaine 3, **avant** de lancer la collecte. |
| **Où** | Terrain : 2 sites. Dépôt : `docs/plan_experience.md`. |
| **Exemple** | Question : « le toit végétal réduit-il la T° ressentie ? » Abri ABRI-01 végétalisé vs ABRI-02 témoin, sur le même campus, même orientation. 12 jours. Comparaison heure par heure (vue SQL `v_effet_vegetal`). |

<div class="done" markdown>**C'est fini quand…** quelqu'un qui n'est pas dans l'équipe peut lire ton plan et dire : « oui, si l'écart est de −2 °C, c'est bien le toit ».</div>
<div class="trap" markdown>**Piège :** comparer un abri à l'ombre d'un arbre à un abri en plein soleil. Tu mesurerais l'arbre, pas ton toit.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L9 · Les données (au moins 5 jours)</h3><span class="when">S3 · du lundi au vendredi (et au-delà)</span></div>

| | |
|---|---|
| **Pourquoi** | Parce que la boucle froide se nourrit de **temps long**. Un jour de mesures, c'est une anecdote. Cinq jours, c'est un début de tendance, avec matins, après-midis, nuits. |
| **Quoi** | La base (ou un export CSV) avec **toutes** les mesures horodatées, et un petit fichier qui décrit chaque colonne (nom, unité, capteur, fréquence). |
| **Comment** | 1. Laisse tourner, ne touche à rien. 2. Chaque jour, vérifie (2 min) que les données arrivent. 3. Note dans le journal tout événement (pluie, coupure, nettoyage). 4. Vendredi : exporte en CSV, ne **supprime jamais** les valeurs bizarres : marque-les. |
| **Quand** | Toute la semaine 3 ; la collecte peut continuer en semaine 4. |
| **Où** | Terrain : les 2 sites. Dépôt : `data/` (export CSV + `data/README.md`). |
| **Exemple** | `mesures_2026-03-02_2026-03-13.csv` : 2 abris × 12 jours × 1 mesure/min ≈ 34 000 lignes. Colonnes : `horodatage, abri_id, pm25, temperature_c, humidite_pct, ...`. |

<div class="done" markdown>**C'est fini quand…** tu as au moins 5 jours consécutifs sur les 2 sites, et chaque trou est expliqué.</div>
<div class="trap" markdown>**Piège :** « nettoyer » les pics gênants. Un pic de PM2.5 à 7h40, c'est peut-être un bus diesel… c'est-à-dire ton sujet !</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L10 · La carte, le graphique et la note de limites</h3><span class="when">S3 · jeudi-vendredi · 4 h</span></div>

| | |
|---|---|
| **Pourquoi** | Pour **répondre à la question** de L1, et le dire honnêtement. Une conclusion sans ses limites n'est pas crédible, et peut même être dangereuse (santé). |
| **Quoi** | 1) **Un** graphique ou **une** carte qui répond à la question (pas dix). 2) Le chiffre clé en une phrase. 3) Une **note de limites** : ce que tes données **ne** disent **pas**. |
| **Comment** | 1. Pars de la question, pas des données. 2. Graphique : intervention vs témoin, par heure de la journée. Carte : `spatial/heatmap.py` (interpolation IDW). 3. Écris le chiffre clé (« −1,8 °C en moyenne entre 12h et 16h »). 4. Écris 5 limites (capteur low-cost, peu de jours, un seul témoin, saison…). |
| **Quand** | Fin de semaine 3. |
| **Où** | Dépôt : `analysis/` (notebook ou script) + `docs/resultats.md` + `docs/limites.md`. |
| **Exemple** | Carte HTML de la heatmap, couche « écart aux témoins » : poches bleues autour des abris végétalisés. Limite : « 12 jours en saison sèche seulement ; non transposable en saison des pluies sans nouvelle mesure ». |

<div class="done" markdown>**C'est fini quand…** ton graphique se comprend **sans toi** en 10 secondes, et ta note de limites contient au moins 5 points.</div>
<div class="trap" markdown>**Piège :** écrire « l'air est sain » parce que la LED est verte. Un capteur low-cost non calibré ne peut **jamais** garantir ça.</div>
</div>

<div class="jalon" markdown>

## Jalon J3 : l'analyse répond à ta question

<div class="checklist" markdown>

- Le plan d'expérience (L8) est écrit **avant** la collecte (la date du commit le prouve).
- Au moins 5 jours de données (L9) sur l'intervention **et** le témoin.
- Un graphique ou une carte (L10) + le chiffre clé en une phrase.
- La note de limites (L10) contient au moins 5 points.
- La boucle froide **calibre** la chaude ? (exemple : seuil ajusté, coefficient appris). Si oui, dis-le !

</div>

</div>

# 5. Semaine 4 : valider et convaincre

<div class="callout navy" markdown>
**L'objectif de la semaine :** vérifier que ton projet **sert vraiment** à quelqu'un, et le rendre **transmissible** : une démo que n'importe qui peut rejouer, une vidéo, une soutenance qui raconte une histoire vraie.
</div>

<div class="card" markdown>
<div class="card-head"><h3>L11 · Les retours usagers (5 à 10)</h3><span class="when">S4 · lundi-mardi · 3 h</span></div>

| | |
|---|---|
| **Pourquoi** | Parce que c'est l'**usager** qui dit si l'action est comprise et utile. Le test « Action » de la boucle se fait avec des humains, pas avec un multimètre. |
| **Quoi** | 5 à 10 retours courts (3 questions), avec : qui (profil, sans nom), ce qu'il a compris, ce qu'il en ferait, ce qu'il changerait. Plus une synthèse : **3 choses à garder, 3 choses à changer**. |
| **Comment** | 1. Va sur le terrain aux heures de vraie utilisation. 2. Demande poliment, explique le projet en une phrase, **demande le consentement**. 3. Montre l'action (LED, message) **sans expliquer** : « que comprenez-vous ? ». 4. Note mot pour mot. 5. Pas de photo de visage sans accord écrit. |
| **Quand** | Début de semaine 4 (il reste le temps d'ajuster). |
| **Où** | Terrain réel. Dépôt : `docs/retours_usagers.md` (anonymisé). |
| **Exemple** | « Vendeuse, 40 ans : "Orange, c'est quand le bus est en retard ?" → la couleur air et l'info bus se mélangent → on ajoute un pictogramme poumon à côté de la LED. » |

<div class="done" markdown>**C'est fini quand…** tu as au moins 5 retours et **une** modification faite grâce à eux.</div>
<div class="trap" markdown>**Piège :** interroger seulement des camarades de promo. Ils savent déjà tout ; ils ne sont pas tes usagers.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L12 · La démo reproductible et la vidéo de secours</h3><span class="when">S4 · mardi-jeudi · 4 h</span></div>

| | |
|---|---|
| **Pourquoi** | Pour que ton projet **survive** à toi : un autre étudiant, un élu ou un partenaire doit pouvoir le relancer. Et pour que la soutenance ne dépende pas du Wi-Fi du jour J. |
| **Quoi** | 1) Un `README.md` avec « Lancer la démo en 5 commandes ». 2) Un script ou des données de démonstration (pour rejouer sans matériel). 3) Une **vidéo de 2 min** qui montre la boucle chaude **en vrai** sur le terrain. |
| **Comment** | 1. Demande à quelqu'un d'une **autre équipe** de suivre ton README sur son PC, **sans ton aide**. 2. Note où il bloque, corrige. 3. Filme : le lieu → le capteur → la mesure qui arrive → l'action qui change. 4. Ajoute des sous-titres. |
| **Quand** | Semaine 4, avant jeudi soir. |
| **Où** | Dépôt : `README.md`, `demo/` (script + données), lien vers la vidéo dans le README. |
| **Exemple** | Dans le patron : `backend/demo.sh` simule la passerelle avec `curl`, et `pytest -q` vérifie le backend sans réseau ni clé d'API. |

<div class="done" markdown>**C'est fini quand…** quelqu'un d'une autre équipe a relancé ta démo **seul** en moins de 15 minutes.</div>
<div class="trap" markdown>**Piège :** « chez moi ça marche ». Si ça ne marche que sur ton PC, ce n'est pas reproductible.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L13 · La soutenance (15 min + 5 min de questions)</h3><span class="when">S4 · vendredi</span></div>

| | |
|---|---|
| **Pourquoi** | Pour **convaincre** : un jury, un élu, un financeur. Un bon projet mal raconté ne sera jamais déployé. |
| **Quoi** | 10 à 12 slides maximum + démo live + vidéo de secours prête. Une histoire en 4 temps : **Pourquoi / Démo / Résultats / Suite**. |
| **Comment** | 2 min : l'usager, le lieu, le problème (une photo du terrain !). 6 min : la démo des deux boucles. 4 min : le chiffre clé, le graphique, les limites. 3 min : ce que disent les usagers, et ce que vous feriez avec 3 mois de plus. **Répétez 2 fois, chronomètre en main.** |
| **Quand** | Vendredi de la semaine 4. Répétitions mercredi et jeudi. |
| **Où** | Salle de soutenance. Dépôt : `docs/soutenance.pdf`. |
| **Exemple** | Ouverture : « 7h40, Grand Marché, 36 °C ressentis. Mme A. attend depuis 20 minutes… ». Clôture : « −1,8 °C, 12 jours, 1 témoin. Prochain abri : Bè-Kpota. » |

<div class="done" markdown>**C'est fini quand…** vous tenez dans les 15 min, chaque membre parle, et la vidéo de secours est sur une clé **et** en ligne.</div>
<div class="trap" markdown>**Piège :** passer 10 minutes sur l'architecture technique. Le jury veut voir **le réel changer**, pas le schéma de vos classes.</div>
</div>

<div class="jalon" markdown>

## Jalon J4 : la démo se rejoue sans toi

<div class="checklist" markdown>

- Au moins 5 retours usagers (L11) et une modification faite grâce à eux.
- Le README permet de relancer la démo (L12), testé par une autre équipe.
- La vidéo de 2 min est en ligne, avec le lien dans le README.
- Les slides (L13) sont dans le dépôt, et la soutenance a été répétée 2 fois.
- Tous les livrables L1 à L12 sont à leur place dans le dépôt.

</div>

</div>

# 6. Boîte à outils

## Le dépôt type

Copie cette organisation dès le premier jour. Chaque livrable a **sa** place : le jury (et ton toi du futur) saura où chercher.

```text
mon-projet/
├── README.md                ← L4 · phrase-projet, équipe, lancer la démo (L12)
├── firmware/                ← code ESP32 / Arduino
├── backend/                 ← API, base de données, tests
├── hardware/
│   └── cablage.png          ← L5
├── data/
│   ├── README.md            ← L9 · description des colonnes
│   └── mesures_*.csv        ← L9
├── analysis/                ← L10 · scripts, notebooks
├── demo/                    ← L12 · données et script de démonstration
└── docs/
    ├── canevas.md / .jpg    ← L1
    ├── matrice_boucle.md    ← L2
    ├── roles.md             ← L3
    ├── energie.md           ← L5
    ├── boitier/             ← L6 · photos
    ├── journal_pannes.md    ← L7
    ├── plan_experience.md   ← L8
    ├── resultats.md         ← L10
    ├── limites.md           ← L10
    ├── retours_usagers.md   ← L11
    ├── soutenance.pdf       ← L13
    └── preuves/             ← J1.png, J2.png, J3.png, J4.png
```

## La grille d'évaluation (100 points)

| Critère | Ce que le jury regarde | Livrables | Points |
|---|---|---|---|
| **Pertinence territoriale** | Un usager précis, un lieu précis, une décision qui compte. | L1, L11 | 20 |
| **Les deux boucles, de bout en bout** | Chaude : mesure → action en secondes. Froide : historique → décision. Les 6 maillons tiennent dehors. | L2, L5, L6, L7, L12 | 25 |
| **Données réelles honnêtes** | Témoin, calibration, trous expliqués, rien de « nettoyé ». | L8, L9 | 20 |
| **Analyse froide et conclusions** | Le graphique répond à la question, avec ses limites. | L10 | 20 |
| **Code, dépôt, communication** | Dépôt rangé, README qui marche, soutenance claire et dans les temps. | L3, L4, L12, L13 | 15 |

## « Je suis bloqué ! »

| Situation | Que faire, tout de suite |
|---|---|
| Mon capteur ne renvoie rien. | Teste-le **seul** avec l'exemple de la bibliothèque. Vérifie l'alimentation (5 V ou 3,3 V ?) et TX/RX inversés. Note tout dans L7. |
| La radio (LoRa/Wi-Fi) ne passe pas. | **Règle des 48 h** : passe en USB + `curl` et avance sur les autres maillons. Reviens à la radio ensuite. |
| La batterie se vide trop vite. | Refais L5 avec des **mesures** au multimètre. Le coupable est souvent la LED ou le capteur toujours allumé : duty-cycle ! |
| Les valeurs sont bizarres. | Compare à Open-Meteo et à un 2ᵉ capteur côte à côte. Vérifie l'emplacement (soleil ? boîtier fermé ?). |
| Je n'ai pas de témoin. | Un témoin imparfait vaut mieux que rien : même capteur, autre site, ou même site **avant / après** l'intervention. Dis-le dans les limites. |
| Mon équipe ne s'entend pas. | Revenez à la phrase-projet (L1) : la bonne décision est celle qui sert l'usager. Si ça bloque encore : l'encadrant. |
| On est en retard sur le jalon. | Réduisez le **périmètre**, pas la **qualité** : un seul capteur, un seul site, mais une boucle **complète** et **vraie**. |
| Le LLM invente des réponses. | Le code calcule, le LLM verbalise. Donne-lui **uniquement** des faits vérifiés (JSON), comme dans l'Assistant Citoyen. |

## Les règles du terrain

<div class="grid2" markdown>
<div class="callout" markdown>
**⚡ Sécurité.** Batteries lithium protégées (BMS), boîtier fermé, câbles fixés. Jamais sur du mobilier public sans l'**accord** de son propriétaire.
</div>
<div class="callout" markdown>
**🔒 Données personnelles.** Position, visage, voix = données personnelles. **Consentement**, minimisation, anonymisation. Rien en clair dans le dépôt.
</div>
<div class="callout" markdown>
**🩺 Honnêteté sanitaire.** Les seuils sont **pédagogiques**. Un capteur low-cost ne dit jamais qu'un air est « sans danger ».
</div>
<div class="callout" markdown>
**🤝 Respect du lieu.** On explique ce qu'on fait aux riverains, on laisse le lieu propre, on démonte à la fin si on nous le demande.
</div>
</div>

## Ton canevas vierge

<div class="fill" markdown>

| Question | Votre réponse |
|---|---|
| **Usager** : qui, quand, quelle vulnérabilité ? | |
| **Décision** à améliorer | |
| **Lieu** exact (GPS, hauteur, ombre/soleil) | |
| **Environnement externe** (chaleur, poussière, foule, coupures…) | |
| **Énergie** | |
| **Capteur** | |
| **Transmission** | |
| **Modèle** | |
| **Trigger chaud** (seuil → action immédiate) | |
| **Action chaude** | |
| **Question froide** (à trancher en 1 mois) | |
| **Témoin** | |
| **Succès** : quel chiffre dans un mois ? | |

</div>

<div class="callout amber" markdown>
**Ta phrase-projet :** « À ______________, ______________ décide mieux de ______________ parce que notre artefact mesure ______________ et déclenche ______________. Dans un mois, nous prouverons ______________ en le comparant à ______________. »
</div>

<div class="callout leaf" markdown>
**Le mot de la fin.** Dans un mois, quelque part dans Lomé, quelqu'un décidera mieux grâce à toi. Ce n'est pas une promesse : c'est un **jalon**. Bon terrain ! 🌍
</div>
