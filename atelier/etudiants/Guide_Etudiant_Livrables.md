<div class="cover" markdown>
<div class="kicker">Guide étudiant · Bootcamp de Lomé</div>

# Ton projet terrain en 1 mois

## Les 13 livrables expliqués simplement : pourquoi, quoi, comment, quand, où

Ce guide est ta **boussole**. Chaque livrable tient sur une fiche, avec un exemple tiré de l'**Abri Bus Intelligent** et le piège classique à éviter.
Pas besoin de tout comprendre aujourd'hui : il suffit d'ouvrir la **bonne fiche** au **bon moment**.

**Ce mois-ci, nous n'avons que des ordinateurs et Internet.** Pas de capteurs, pas de passerelle, pas de bus équipés : le terrain est **simulé**, la méthode reste **entière**. Commence par la section 0.

<img src="../assets/mois_4_sprints.svg" alt="Un mois, quatre sprints, quatre jalons">

<div class="foot">Méthode « Penser l'Espace, Déployer le Réel » (Loïc Lauréote) · Patron : dépôt communalis_smart_bus_shelter</div>
</div>

# Sommaire

<div class="toc" markdown>

- **0. Le besoin, en clair**
    - Ce qu'on a, ce qu'on n'a pas
    - Chaque maillon et son jumeau simulé
    - Réel ou simulé : savoir le dire
    - Lancer le terrain virtuel
- **1. Ton mois en une page**
    - Comment lire une fiche
    - Les mots à connaître
- **2. Semaine 1 : cadrer et brancher**
    - L1 Canevas · L2 Matrice boucle
    - L3 Rôles · L4 Dépôt Git
    - Jalon J1
- **3. Semaine 2 : adapter et fiabiliser**
    - L5 Flux + budget d'appels · L6 Capteur virtuel honnête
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

# 0. Le besoin, en clair

## Le problème, à Lomé

7h40, arrêt **Grand Marché**. Il fait 36 °C ressentis, l'Harmattan soulève la poussière. Une femme enceinte attend, sans savoir si le bus arrive dans 3 minutes ou dans 25. Elle ne sait pas non plus si l'air est mauvais, ni si la pluie arrive.

Pourtant, **l'information existe** : modèles météo, qualité de l'air, position des bus. Elle n'arrive simplement **pas là où la décision se prend** : à l'arrêt, au moment d'attendre.

<div class="callout amber" markdown>
**Le besoin :** qu'un usager, à un arrêt de Lomé, sache en un coup d'œil s'il doit **attendre**, **s'abriter** ou **partir**. Et que la ville sache, avec des chiffres, **où** et **quand** agir.
</div>

## Ce qu'on construit : l'abri bus intelligent

<figure class="photo"><img src="../assets/abri_bus_intelligent.jpg" alt="L'abri bus intelligent à développer"><figcaption>Le mobilier urbain à développer (visuel d'intention, image générée, pas un abri existant). Toit solaire : <em>Énergie</em> · afficheur bus, air, température : <em>Action</em> · boîtiers à persiennes : <em>Capteur</em> · mur végétal : actionneur physique, à comparer à un abri témoin · borne : l'Assistant citoyen.</figcaption></figure>

Chaque élément de l'image est un maillon de la boucle. Pendant le mois, tu n'as pas le matériel : chaque élément a un **jumeau logiciel** (voir plus bas), et l'afficheur devient la page `/ecran`.

## Ce qu'on a, ce qu'on n'a pas

<div class="grid2" markdown>
<div class="callout leaf" markdown>
**✅ Ce que nous avons**

- des **ordinateurs** (Windows, Linux ou Mac) ;
- **Internet** (avec des coupures, et c'est bien : c'est réaliste) ;
- Python, le dépôt patron, une base SQLite ;
- **Open-Meteo** : météo et qualité de l'air, **gratuites**, sans clé, pour n'importe quel point de Lomé ;
- de **vrais usagers** à de **vrais arrêts**, pour les interroger.
</div>
<div class="callout off-block" markdown>
<span class="absent">NON DISPONIBLE</span> **Ce que nous n'avons pas**

- <span class="off">capteurs de particules SDS011 et de chaleur BME280</span> ;
- <span class="off">cartes ESP32, bandeau LED</span> ;
- <span class="off">passerelle radio LoRa</span> ;
- <span class="off">panneau solaire, batterie LiFePO4</span> ;
- <span class="off">bus équipés d'un GPS, téléphones des chauffeurs</span>.
</div>
</div>

**Alors on garde la logique, et on simule le terrain.** La boucle a toujours ses **6 maillons**. Ceux qui demandent du matériel sont remplacés par un **jumeau logiciel** qui produit **exactement les mêmes données**, au même format, à la même fréquence. Le backend ne voit pas la différence. Toi, tu la connais, et tu la dis.

## Chaque maillon et son jumeau simulé

| Maillon | Prévu sur le terrain (absent) | Dans notre mois, sur PC | Statut |
|---|---|---|---|
| **Énergie** | <span class="off">panneau 20 W + batterie, 30-40 Wh/jour</span> | le PC sur secteur. Les **délestages** et coupures d'Internet existent : le simulateur garde les trames dans un **tampon** et les renvoie au retour du réseau. Le « budget », c'est le **nombre d'appels** à Open-Meteo. | <span class="tag leaf">RÉEL</span> |
| **Capteur** air et chaleur | <span class="off">SDS011 (PM2.5), BME280 (T, HR)</span> | **Open-Meteo** interrogé aux **coordonnées GPS de l'abri** : température, humidité, pluie, PM2.5. Le simulateur ajoute les **effets locaux** qu'Open-Meteo ne voit pas (pot d'échappement d'un bus qui passe, toit végétal). | <span class="tag leaf">RÉEL</span> + <span class="sim">SIMULÉ</span> |
| **Capteur** bus | <span class="off">GPS du téléphone du chauffeur</span> | des **bus virtuels** qui roulent sur le tracé de la ligne L1 (Grand Marché → Campus), ralentissent aux heures de pointe et sous la pluie, et **poussent leur position GPS toutes les 5 s**. | <span class="sim">SIMULÉ</span> |
| **Transmission** | <span class="off">radio LoRa 868 MHz → passerelle → HTTPS</span> | `simulateur.py` joue la passerelle : il envoie en HTTPS **la même trame JSON**, avec la même clé d'API. | <span class="tag leaf">RÉEL</span> |
| **Modèle** | seuils OMS, T° ressentie, ETA × k_pluie | **inchangé** : c'est le même `backend/main.py`. | <span class="tag leaf">RÉEL</span> |
| **Trigger** | cycle 60 s, PM2.5 ≥ 35, pluie annoncée | **inchangé**. | <span class="tag leaf">RÉEL</span> |
| **Action** | <span class="off">bandeau LED sur l'abri</span> | la page **`/ecran`** (une « LED virtuelle » : couleur, pulsation si chaleur, bande bleue si pluie, « bus dans X min »), à ouvrir sur un PC ou un **téléphone**, plus l'assistant citoyen. | <span class="tag leaf">RÉEL</span> |

<div class="callout navy" markdown>
**Ta mission en une phrase :** faire tourner sur vos PC la boucle **complète** (données → API → base → décision → écran) pour qu'à un arrêt de Lomé, un usager sache s'il doit **attendre, s'abriter ou partir**, puis **prouver** que votre chaîne dit vrai.
</div>

## Réel ou simulé : savoir le dire

Un simulateur est un outil puissant **et** dangereux : il peut te faire croire (et faire croire au jury) à des résultats qui n'existent pas. La règle est donc simple : **chaque donnée a une étiquette**. Dans la base, les trames du simulateur portent `source = 'capteur_virtuel'`, jamais `capteur_local`.

| Donnée | D'où elle vient | Ce qu'elle vaut |
|---|---|---|
| Température, humidité, pluie | **Open-Meteo** (prévision et historique) | **réelle**, mais c'est un **modèle** sur une maille d'environ 10 km : il ne voit ni l'ombre de l'abri ni le goudron chaud. |
| PM2.5 de fond | **Open-Meteo Air Quality** (modèle CAMS) | **réelle** mais très **grossière** (environ 40 km) : tous les abris de Lomé ont la même valeur. |
| PM2.5 près du bus, heure de pointe | le simulateur (hypothèses écrites dans `simulateur/simulateur.py`) | **simulée** : à présenter comme une hypothèse. |
| Effet du toit végétal | **injecté** par le simulateur : −1,8 °C à 14h | **simulé** : tu dois le **retrouver** par l'analyse (preuve que ta chaîne mesure juste), pas l'annoncer comme un résultat. |
| Position et retard des bus | bus virtuels, vitesse 18 km/h, ralentis par la pluie | **simulée**. |
| Ce que comprennent les usagers | **tes interviews** à un vrai arrêt | **réelle**. |

<div class="trap" markdown>**Piège n°1 du mois :** écrire dans ta soutenance « le toit végétal rafraîchit de 1,8 °C ». **Faux** : c'est le simulateur qui l'a mis. La bonne phrase : « notre chaîne retrouve un écart de −1,7 °C quand on en injecte −1,8 °C : elle est prête pour de vraies mesures ».</div>

Et pour avoir **aussi** un vrai résultat, pose une **question réelle** sur les données réelles d'Open-Meteo (jusqu'à 92 jours d'historique) : combien d'heures par jour le ressenti dépasse 38 °C au Grand Marché ? Les pics de PM2.5 de l'Harmattan tombent-ils aux heures de pointe ? Quand conseiller le bus plutôt que la marche ?

## Lancer le terrain virtuel (10 minutes)

```bash
# 1. Une fois : installer
python -m venv .venv
. .venv/bin/activate                 # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt

# 2. Terminal 1 : le backend (le même que sur le vrai terrain)
cd backend
uvicorn main:app --port 8000

# 3. Terminal 2 : le terrain virtuel (abris + bus + passerelle)
python simulateur/simulateur.py --bus 3

# 4. Navigateur : la « LED virtuelle » de l'abri
#    http://localhost:8000/ecran?abri=ABRI-01
```

| Pour… | Commande |
|---|---|
| « souffler sur le capteur » | `python simulateur/simulateur.py --pm25 45` |
| « mettre un doigt sur le capteur de chaleur » | `python simulateur/simulateur.py --plus-chaud 8` |
| faire pleuvoir sur la ligne | `python simulateur/simulateur.py --pluie 8` |
| tester la robustesse (5 % de trames perdues) | `python simulateur/simulateur.py --pannes 0.05` |
| travailler **sans Internet** (météo synthétique) | `python simulateur/simulateur.py --hors-ligne` |
| remplir la base avec 30 jours d'historique | `python simulateur/simulateur.py --historique 30` |
| rejouer **exactement** la même simulation | ajouter `--graine 42` |

<div class="callout teal" markdown>
**Sur un téléphone :** lance le backend avec `uvicorn main:app --host 0.0.0.0 --port 8000`, puis ouvre `http://<ip-du-pc>:8000/ecran` sur un téléphone connecté au même Wi-Fi : c'est l'écran que tu montreras aux usagers.

**Bonus terrain :** un étudiant avec un smartphone peut **devenir le chauffeur**. Il ouvre `/driver` dans un bus réel, et sa position remplace un bus virtuel. Le navigateur n'autorise le GPS qu'en **HTTPS** : passe par un tunnel (par exemple `cloudflared tunnel --url http://localhost:8000`). Le jour où le matériel arrive, on arrête le simulateur, on branche la passerelle : **le backend, la base et l'analyse ne changent pas d'une ligne**.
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

- <span class="tag hot">CHAUDE</span> en **secondes**, elle aide quelqu'un **maintenant** (« l'écran passe à l'orange : évitez d'attendre ici ») ;
- <span class="tag cold">FROIDE</span> en **jours**, elle aide à **décider pour demain** (« au Grand Marché, le ressenti dépasse 38 °C de 12h à 16h : c'est là qu'il faut de l'ombre »).

Le mois se découpe en **4 sprints d'une semaine**. Chaque sprint se termine par un **jalon** : on ne passe à la suite que si le jalon est franchi.

| Semaine | Thème | Tes livrables | Le jalon du vendredi |
|---|---|---|---|
| **S1** | Cadrer & brancher | L1 Canevas · L2 Matrice boucle · L3 Rôles · L4 Dépôt Git | **J1** une trame de ton capteur virtuel est dans ta base |
| **S2** | Adapter & fiabiliser | L5 <span class="off">Câblage + énergie</span> Flux + budget d'appels · L6 <span class="off">Boîtier</span> Capteur virtuel honnête · L7 Journal des pannes | **J2** 48 h sans intervention, coupures comprises |
| **S3** | Collecter & analyser | L8 Plan d'expérience · L9 Données ≥ 5 jours · L10 Carte + limites | **J3** l'analyse répond à ta question **et** retrouve la vérité du simulateur |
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
| **Capteur** | Ce qui transforme le réel en nombre. | <span class="off">SDS011, BME280</span> ici : Open-Meteo aux coordonnées de l'abri. |
| **Capteur virtuel** | Un programme qui produit les mêmes données qu'un capteur, au même format, en disant d'où elles viennent. | `simulateur.py`, trames `source = capteur_virtuel`. |
| **Open-Meteo** | Un service gratuit de météo et de qualité de l'air, calculé par des modèles. | T°, humidité, pluie, PM2.5 à l'arrêt Grand Marché. |
| **Vérité terrain simulée** | Un effet que le simulateur cache volontairement, pour vérifier que l'analyse le retrouve. | −1,8 °C à 14h sous l'abri végétalisé. |
| **Trigger** | La règle qui décide *quand* agir. | PM2.5 > 35 → orange. |
| **Action / Actionneur** | Ce qui change dans le monde. | <span class="off">Couleur de la LED</span> couleur de l'écran `/ecran`, message. |
| **Boucle chaude** | Mesure → décision immédiate (secondes). | « Bus dans 6 min, pluie dans 20 min. » |
| **Boucle froide** | Historique → décision long terme (jours, saisons). | Carte de chaleur, effet du toit végétal. |
| **Témoin** | Le point de comparaison « sans ton intervention ». | Un abri **non** végétalisé, dans la même rue. |
| <span class="off">Duty-cycle</span> | <span class="off">Allumer un composant une partie du temps.</span> Ici, l'équivalent : n'appeler Open-Meteo que toutes les 10 min (cache). | <span class="off">SDS011 30 s par minute.</span> |
| **Jalon** | La preuve à montrer en fin de semaine. | J1 : une trame virtuelle dans la base. |
| **Patron** | Un projet complet qui marche déjà, à transposer. | Ce dépôt ! |

# 2. Semaine 1 : cadrer et brancher

<div class="callout navy" markdown>
**L'objectif de la semaine :** savoir **pour qui** et **pour quoi** on travaille, et faire passer **une trame** de ton capteur virtuel (vraies données Open-Meteo à la position de ton lieu) jusqu'à la base. Moche, lente, fragile : peu importe. **Elle doit passer.**
</div>

<div class="card" markdown>
<div class="card-head"><h3>L1 · Le canevas de situation</h3><span class="when">S1 · lundi · 2 h</span></div>

| | |
|---|---|
| **Pourquoi** | Pour partir d'un **humain situé**, et pas d'une technologie. C'est la boussole de tout le mois : chaque choix technique devra s'y rattacher. |
| **Quoi** | Une page qui répond à : qui est l'usager ? Quelle décision veut-on améliorer ? Où exactement (coordonnées GPS) ? Quand ? Quel environnement externe ? Quelle question froide ? Quel témoin ? Et pour chaque donnée : **réelle ou simulée** ? |
| **Comment** | 1. Va **sur le terrain** 30 min et observe (photos, notes). 2. Remplis le canevas vierge (fin du guide) en équipe. 3. Écris ta **phrase-projet** : « À [lieu], [usager] décide mieux de [décision] parce que… ». 4. Fais-la valider par l'encadrant. |
| **Quand** | Lundi de la semaine 1. On y revient si le terrain contredit nos hypothèses. |
| **Où** | Terrain : le lieu réel de ton projet. Dépôt : `docs/canevas.md` (+ `docs/canevas.jpg`, photo du papier). |
| **Exemple** | « À l'arrêt Grand Marché, les usagers vulnérables décident mieux s'ils attendent ou s'abritent, parce que l'abri affiche l'air, la chaleur et les minutes avant le bus. Dans un mois, nous prouverons que notre chaîne retrouve un écart de chaleur injecté, et nous dirons à quelles heures le ressenti y dépasse 38 °C. » |

<div class="done" markdown>**C'est fini quand…** ta phrase-projet tient en 2 lignes, contient un **lieu précis**, un **usager précis** et un **effet chiffrable**, et l'encadrant a dit « go ».</div>
<div class="trap" markdown>**Piège :** écrire « améliorer la ville » ou « aider les gens ». Trop flou : personne ne peut mesurer ça en un mois.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L2 · La matrice boucle</h3><span class="when">S1 · lundi-mardi · 1 h 30</span></div>

| | |
|---|---|
| **Pourquoi** | Pour **n'oublier aucun maillon**. Un maillon oublié (souvent l'énergie ou l'action) = un système qui ne tient pas dehors. |
| **Quoi** | Un tableau de 6 lignes (Énergie, Capteur, Transmission, Modèle, Trigger, Action) × 2 colonnes (boucle **chaude**, boucle **froide**), rempli pour **ton** projet. |
| **Comment** | 1. Copie la matrice de l'abri (dossier technique, section 3). 2. Remplace chaque case par ton cas. 3. Pour chaque case qui demande du **matériel**, écris le matériel prévu en gris **et** son jumeau simulé. 4. Entoure en rouge les cases dont tu n'es **pas sûr** : ce sont tes risques, chacun avec un **plan B**. |
| **Quand** | Lundi après-midi, puis mise à jour chaque vendredi. |
| **Où** | Dépôt : `docs/matrice_boucle.md`. |
| **Exemple** | Capteur chaud : « <span class="off">SDS011</span> → PM2.5 Open-Meteo + effet bus simulé ». Trigger chaud : « PM2.5 > 35 µg/m³ → ORANGE ». Trigger froid : « chaque nuit, calcul de l'écart végétalisé − témoin ». Case rouge : « Internet coupé pendant la démo ? Plan B : `--hors-ligne` ». |

<div class="done" markdown>**C'est fini quand…** les 12 cases sont remplies, et chaque case rouge a son plan B.</div>
<div class="trap" markdown>**Piège :** laisser la ligne **Action** vide ou écrire « afficher sur un dashboard ». Un dashboard que personne ne regarde ne change aucune décision.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L3 · La carte des rôles</h3><span class="when">S1 · lundi · 30 min</span></div>

| | |
|---|---|
| **Pourquoi** | Pour que **trois cultures** (Terrain virtuel, Software, Design) travaillent sur la même boucle, sans que tout repose sur une seule personne. |
| **Quoi** | Qui est **référent** de chaque métier, qui est **binôme**, et qui fait quoi cette semaine. Plus une règle de décision (« en cas de désaccord, on… »). |
| **Comment** | 1. Chacun dit ce qu'il **sait faire** et ce qu'il **veut apprendre**. 2. Un référent par colonne : <span class="off">⚡ Électronique</span> 🛰️ Terrain virtuel (simulateur, Open-Meteo, pannes, fiches du futur matériel), 💻 Software, 🎨 Design. 3. Chaque référent a un binôme qui apprend avec lui. 4. On choisit un « gardien du jalon » qui vérifie la preuve du vendredi. |
| **Quand** | Lundi de la semaine 1. On révise si quelqu'un est bloqué. |
| **Où** | Dépôt : `docs/roles.md` (et dans le `README.md`). |
| **Exemple** | 🛰️ Afi : simulateur, Open-Meteo, budget d'appels, pannes. 💻 Kodjo : API, base, tests. 🎨 Mawuli : écran `/ecran`, choix des arrêts, interviews d'usagers. Gardienne du jalon : Afi. |

<div class="done" markdown>**C'est fini quand…** chaque métier a un référent **et** un binôme, et toute l'équipe sait qui valide le jalon.</div>
<div class="trap" markdown>**Piège :** le « Design » réduit à faire les slides à la fin. Le designer décide **quels** arrêts on simule (et visite) et **comment** l'usager comprend l'écran : dès le lundi.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L4 · Le dépôt Git et son README</h3><span class="when">S1 · mardi · 1 h</span></div>

| | |
|---|---|
| **Pourquoi** | Pour que **tout** le projet (code, données, photos, décisions) soit au même endroit, **daté**, et rejouable par quelqu'un d'autre. C'est ta mémoire, et ta preuve. |
| **Quoi** | Un dépôt avec la même organisation que le patron (`simulateur/`, `backend/`, `data/`, `docs/`…) et un `README.md` qui dit : quoi, pour qui, ce qui est réel, ce qui est simulé, comment lancer. |
| **Comment** | 1. Crée le dépôt (une personne), invite les autres. 2. Copie l'arborescence du patron (section « Le dépôt type »). 3. Écris le README en 10 lignes. 4. Règle d'équipe : **un commit chaque soir**, avec un message clair. |
| **Quand** | Mardi de la semaine 1, puis tous les jours. |
| **Où** | GitHub (ou équivalent). Lien dans `docs/roles.md`. |
| **Exemple** | `git commit -m "simulateur: coordonnées de l'arrêt Bè-Kpota"` plutôt que `git commit -m "update"`. |

<div class="done" markdown>**C'est fini quand…** un camarade d'une autre équipe peut cloner le dépôt et comprendre en 2 minutes ce que vous faites.</div>
<div class="trap" markdown>**Piège :** garder le code sur une clé USB ou un seul PC « jusqu'à ce qu'il marche ». Le jour où le PC tombe en panne, tout disparaît.</div>
</div>

<div class="jalon" markdown>

## Jalon J1 : une trame virtuelle dans ta base

<div class="callout leaf" markdown>
**Le test :** ton capteur virtuel, réglé sur les **coordonnées de ton lieu**, envoie une trame (vraies données Open-Meteo) qui arrive dans **ta** base de données, **et** un bus virtuel apparaît dans `/attente`. Tu peux le montrer avec une requête SQL ou une capture de l'API. <span class="off">Capteur physique, dehors</span> : pour le jour où le matériel arrive.
</div>

<div class="checklist" markdown>

- Le canevas (L1) est validé et la phrase-projet est affichée dans le README.
- La matrice boucle (L2) est remplie, avec les risques en rouge.
- Les rôles (L3) sont attribués.
- Le dépôt (L4) existe et toute l'équipe a commité au moins une fois.
- **Une** trame est dans la base : capture de `SELECT source, abri_id, pm25, temperature_c FROM mesures_environnement ORDER BY horodatage DESC LIMIT 5;` dans `docs/preuves/J1.png` (on doit y lire `capteur_virtuel`).
- L'écran `/ecran` de ton abri s'allume, et affiche « bus dans X min ».

</div>

</div>

<div class="callout amber" markdown>
**Astuce de la semaine :** si le simulateur te paraît trop gros, commence par **une** trame envoyée à la main avec `curl` (regarde `backend/demo.sh`) : la **chaîne** est prouvée, tu amélioreras le maillon ensuite. Pour adapter le simulateur à **ton** lieu, change seulement les coordonnées des abris et le tracé de la ligne en haut de `simulateur/simulateur.py`.
</div>

# 3. Semaine 2 : adapter et fiabiliser

<div class="callout navy" markdown>
**L'objectif de la semaine :** que ton système **tienne tout seul pendant 48 h**. <span class="off">Chaleur, poussière, batterie, faux contacts</span> : pas ce mois-ci. Mais la réalité de Lomé te rattrape quand même : **délestages**, Internet qui tombe, API qui ne répond pas, PC qui redémarre. Bonne nouvelle : chaque panne notée est une connaissance gagnée.
</div>

<div class="callout off-block" markdown>
<span class="absent">NON DISPONIBLE CE MOIS-CI</span> <span class="off">**L5 Câblage et budget énergie** (schéma des broches, Wh/jour, autonomie sur batterie) et **L6 Boîtier protégé** (IP65, capteur ventilé à l'ombre, test au jet d'eau).</span> La logique reste : on doit savoir **de quoi vit** le système et **ce que vaut** chaque mesure. Les deux fiches deviennent :
</div>

<div class="card" markdown>
<div class="card-head"><h3>L5 · Le schéma de flux et le budget d'appels</h3><span class="when">S2 · lundi-mardi · 3 h</span></div>

| | |
|---|---|
| **Pourquoi** | C'est le maillon **Énergie** version PC : savoir **de quoi vit** ton système (secteur, Internet, quotas d'API) et **ce qui se passe quand ça manque**. Et permettre à quelqu'un d'autre de **refaire** le montage. |
| **Quoi** | 1) Un **schéma de flux** : chaque boîte (Open-Meteo, simulateur, tampon, API, base, écran), chaque flèche avec sa **fréquence** et son **format**. 2) Un **budget** : appels Open-Meteo par jour (limite gratuite : 10 000), trames par jour, taille de la base après 1 mois. 3) Ce qui se passe en cas de **délestage**. |
| **Comment** | 1. Dessine le schéma **avant** de modifier le code. 2. Compte : abris × appels × fréquence. 3. Coupe le Wi-Fi 5 min pendant que le simulateur tourne : vérifie que les trames vont dans `simulateur/tampon.jsonl` puis **repartent** au retour du réseau. 4. Si le budget déborde : **cache** plus long, moins d'abris interrogés, mesure moins fréquente (c'est l'équivalent du duty-cycle). |
| **Quand** | Début de semaine 2. |
| **Où** | Ton PC et le réseau de l'école. Dépôt : `docs/flux.png` et `docs/budget.md`. |
| **Exemple** | 3 abris × 2 appels (météo + air) toutes les 10 min = **864 appels/jour**, soit 9 % du quota gratuit. Trames : 3 abris × 1 440/jour ≈ 4 300 lignes/jour ≈ 1 Mo/jour. Coupure de 5 min : 15 trames tamponnées, toutes renvoyées. |

<div class="done" markdown>**C'est fini quand…** tu peux répondre en une phrase à : « que se passe-t-il, et que perd-on, si Internet tombe 1 heure ? ».</div>
<div class="trap" markdown>**Piège :** appeler Open-Meteo **à chaque trame** (toutes les 60 s, pour chaque abri). Tu dépasses le quota, et les valeurs ne changent de toute façon que toutes les 15 min à 1 h.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L6 · La fiche du capteur virtuel honnête</h3><span class="when">S2 · mardi-mercredi · 3 h</span></div>

| | |
|---|---|
| **Pourquoi** | Un capteur mal placé mesure n'importe quoi. Un capteur **virtuel** mal décrit **ment**, et personne ne s'en aperçoit. Cette fiche, c'est ton « boîtier » : elle protège tes données contre les mauvaises interprétations. |
| **Quoi** | Pour **chaque** donnée : la source (Open-Meteo, simulateur, interview), la **résolution** (maille en km), la **fréquence**, le **retard**, ce qu'elle **ne voit pas**, et si elle est **réelle** ou **simulée**. Plus les coordonnées GPS exactes de chaque abri (et une photo du vrai lieu si tu peux y aller). Plus, pour plus tard, le **matériel** qui la remplacerait. |
| **Comment** | 1. Lis la documentation d'Open-Meteo (paramètres `current`, `hourly`, `past_days`). 2. Compare, pour un même moment, la trame dans ta base et la réponse brute d'Open-Meteo : elles doivent coïncider (hors effets simulés). 3. Liste chaque hypothèse du simulateur (en haut de `simulateur.py`) et **justifie-la** ou marque-la « à vérifier ». 4. Va au vrai arrêt 30 min : ce que tu vois (soleil, trafic, ombre) confirme-t-il les hypothèses ? |
| **Quand** | Semaine 2, après L5. |
| **Où** | Dépôt : `docs/capteur_virtuel.md` (+ photos du lieu dans `docs/terrain/`). |
| **Exemple** | « PM2.5 : Open-Meteo Air Quality (CAMS), maille ≈ 40 km, horaire, **réelle** mais identique pour tous les abris. + 15 µg/m³ quand un bus est à moins de 60 m : **simulé**, hypothèse à vérifier. Matériel futur : SDS011 à 1,5 m. » |

<div class="done" markdown>**C'est fini quand…** chaque colonne de ta base a sa ligne dans la fiche, et un inconnu peut dire pour chaque chiffre : « ça, c'est réel ; ça, c'est simulé ».</div>
<div class="trap" markdown>**Piège :** croire qu'Open-Meteo « mesure » à l'arrêt. C'est un **modèle** : il donne la même valeur à deux abris distants de 500 m. Les différences entre tes abris viennent **du simulateur**.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L7 · Le journal des pannes et le test 48 h</h3><span class="when">S2 · toute la semaine</span></div>

| | |
|---|---|
| **Pourquoi** | Parce que **tout** tombe en panne, même sur un PC, et que la seule façon de progresser est de noter **quoi, quand, pourquoi, comment on a réparé**. C'est aussi ce qui impressionne le plus un jury. |
| **Quoi** | Un fichier où chaque ligne = une panne : date/heure, symptôme, cause trouvée, correction, temps perdu. Plus la **preuve du test de 48 h** (courbe des trames sans trou, ou chaque trou expliqué). |
| **Comment** | 1. Ouvre le fichier dès lundi. 2. Chaque panne, même « bête », y va. 3. Mercredi soir : lance backend + simulateur avec `--pannes 0.05` (5 % de trames perdues) et **ne touche plus à rien pendant 48 h**. 4. Vendredi : trace les trames dans le temps et repère les trous. |
| **Quand** | Toute la semaine 2 ; test de 48 h du mercredi soir au vendredi soir. |
| **Où** | Un PC qui reste allumé (avec l'accord de l'école). Dépôt : `docs/journal_pannes.md` + `docs/preuves/J2.png`. |
| **Exemple** | « Mar. 14h20 · plus aucune trame depuis 40 min · délestage, le PC a redémarré et le simulateur ne s'est pas relancé · ajout d'un lancement automatique au démarrage · 1 h perdue. » <span class="off">« LED figée en rouge · 74AHCT125 ajouté »</span> |

<div class="done" markdown>**C'est fini quand…** la courbe des 48 h n'a pas de trou de plus de 10 minutes, ou chaque trou est **expliqué** dans le journal.</div>
<div class="trap" markdown>**Piège :** réparer sans noter. Une semaine plus tard, la même panne revient, et personne ne se souvient de la solution.</div>
</div>

<div class="jalon" markdown>

## Jalon J2 : 48 h sans intervention, coupures comprises

<div class="checklist" markdown>

- Le schéma de flux et le budget d'appels (L5) sont dans le dépôt.
- La fiche du capteur virtuel (L6) dit, pour chaque donnée, si elle est réelle ou simulée.
- Le journal des pannes (L7) a au moins 3 entrées (si tu n'en as pas, tu n'as pas assez testé !).
- La courbe des 48 h est dans `docs/preuves/J2.png`, avec **au moins une coupure rattrapée** par le tampon.
- <span class="off">Le boîtier est installé sur le terrain</span> : pour le jour où le matériel arrive.

</div>

</div>

# 4. Semaine 3 : collecter et analyser

<div class="callout navy" markdown>
**L'objectif de la semaine :** passer de « ça marche » à « **on sait quelque chose** ». C'est la semaine de la **boucle froide**, avec **deux questions** : une question de **validation** (ma chaîne retrouve-t-elle la vérité cachée du simulateur ?) et une question **réelle** (que disent les vraies données Open-Meteo sur mon lieu ?).
</div>

<div class="card" markdown>
<div class="card-head"><h3>L8 · Le plan d'expérience (avec témoin)</h3><span class="when">S3 · lundi · 1 h 30</span></div>

| | |
|---|---|
| **Pourquoi** | Une mesure seule ne prouve rien. « Il fait 31 °C sous l'abri » ne dit pas si le toit végétal **aide**. Il faut **comparer** à un point sans intervention : le **témoin**. |
| **Quoi** | Une page qui dit, pour **chaque** question : l'hypothèse, le site **intervention** et le site **témoin** (coordonnées GPS), la durée, la fréquence, la comparaison prévue, le résultat **attendu** (pour la validation) et ce qui pourrait fausser le résultat. |
| **Comment** | 1. **Validation** : note la vérité cachée du simulateur (ex. −1,8 °C à 14h) **avant** de regarder les résultats, puis prévois la requête qui doit la retrouver. 2. **Question réelle** : reprends la question froide de L1, et choisis les variables Open-Meteo qui y répondent. 3. Choisis un témoin **le plus semblable possible**. 4. Fixe la durée (≥ 5 jours en direct, ou jusqu'à 92 jours d'historique). |
| **Quand** | Lundi de la semaine 3, **avant** de lancer la collecte. |
| **Où** | Dépôt : `docs/plan_experience.md`. <span class="off">Terrain : 2 abris équipés, capteurs côte à côte 1 jour pour la calibration croisée.</span> |
| **Exemple** | Validation : « ABRI-01 végétalisé vs ABRI-02 témoin, 30 jours rejoués (`--historique 30`) : on doit retrouver −1,8 ± 0,3 °C entre 13h et 15h (vue `v_effet_vegetal`) ». Question réelle : « sur 92 jours d'historique Open-Meteo au Grand Marché, combien d'heures par jour le ressenti dépasse 38 °C, et à quelles heures ? » |

<div class="done" markdown>**C'est fini quand…** quelqu'un qui n'est pas dans l'équipe peut lire ton plan et dire : « oui, si vous retrouvez −1,8 °C, votre chaîne mesure juste ».</div>
<div class="trap" markdown>**Piège :** régler l'analyse **après** avoir vu le résultat, jusqu'à « tomber juste ». Écris la requête **avant**, et garde le premier résultat, même faux : il t'apprend quelque chose.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L9 · Les données (au moins 5 jours)</h3><span class="when">S3 · du lundi au vendredi (et au-delà)</span></div>

| | |
|---|---|
| **Pourquoi** | Parce que la boucle froide se nourrit de **temps long**. Un jour de mesures, c'est une anecdote. Cinq jours, c'est un début de tendance, avec matins, après-midis, nuits. |
| **Quoi** | La base (ou un export CSV) avec **toutes** les trames horodatées et **étiquetées** (`source`), et un petit fichier qui décrit chaque colonne (nom, unité, source, réel/simulé, fréquence). |
| **Comment** | 1. Laisse tourner le simulateur en temps réel, ne touche à rien. 2. **En plus**, rejoue l'historique réel : `python simulateur/simulateur.py --historique 30 --graine 42`. 3. Chaque jour, vérifie (2 min) que les données arrivent. 4. Note dans le journal tout événement (coupure, redémarrage). 5. Vendredi : exporte en CSV, ne **supprime jamais** les valeurs bizarres : marque-les. |
| **Quand** | Toute la semaine 3 ; la collecte peut continuer en semaine 4. |
| **Où** | Dépôt : `data/` (export CSV + `data/README.md`). Note la **graine** et la commande : quelqu'un doit pouvoir regénérer exactement les mêmes données. |
| **Exemple** | `--historique 30` sur 3 abris : environ 13 000 trames et 1 350 trajets de bus, en une minute. Colonnes : `horodatage, abri_id, source, pm25, temperature_c, humidite_pct, ...`. |

<div class="done" markdown>**C'est fini quand…** tu as au moins 5 jours consécutifs sur les 2 sites, et chaque trou est expliqué.</div>
<div class="trap" markdown>**Piège :** « nettoyer » les pics gênants. Un pic de PM2.5 à 7h40, c'est peut-être un bus diesel… c'est-à-dire ton sujet !</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L10 · La carte, le graphique et la note de limites</h3><span class="when">S3 · jeudi-vendredi · 4 h</span></div>

| | |
|---|---|
| **Pourquoi** | Pour **répondre à la question** de L1, et le dire honnêtement. Une conclusion sans ses limites n'est pas crédible, et peut même être dangereuse (santé). |
| **Quoi** | 1) **Un** graphique ou **une** carte qui répond à la question (pas dix). 2) Le chiffre clé en une phrase. 3) Une **note de limites** : ce que tes données **ne** disent **pas**. |
| **Comment** | 1. Pars de la question, pas des données. 2. Graphique : intervention vs témoin, par heure de la journée. Carte : `spatial/heatmap.py --db backend/lome.db` (interpolation IDW, étiquetée « capteurs virtuels »). 3. Écris **deux** chiffres clés : la validation (« −1,7 °C retrouvés pour −1,8 °C injectés ») et la question réelle (« ressenti ≥ 38 °C de 12h à 16h, 4 h par jour en moyenne »). 4. Écris 5 limites (modèle à maille grossière, effets simulés, peu de jours, saison…). |
| **Quand** | Fin de semaine 3. |
| **Où** | Dépôt : `analysis/` (notebook ou script) + `docs/resultats.md` + `docs/limites.md`. |
| **Exemple** | Carte HTML de la heatmap, couche « écart aux témoins » : poches bleues autour des abris végétalisés, **titrée « simulé »**. Limite : « effet végétal injecté, pas mesuré ; PM2.5 identique pour tous les abris car maille CAMS ≈ 40 km ; décembre, Harmattan, peu de pluie : le coefficient de pluie reste à sa valeur par défaut ». |

<div class="done" markdown>**C'est fini quand…** ton graphique se comprend **sans toi** en 10 secondes, et ta note de limites contient au moins 5 points.</div>
<div class="trap" markdown>**Piège :** écrire « l'air est sain » parce que l'écran est vert. Un modèle à 40 km (et, demain, un capteur low-cost non calibré) ne peut **jamais** garantir ça.</div>
</div>

<div class="jalon" markdown>

## Jalon J3 : l'analyse répond à ta question et retrouve la vérité

<div class="checklist" markdown>

- Le plan d'expérience (L8) est écrit **avant** la collecte (la date du commit le prouve).
- Au moins 5 jours de données (L9) sur l'intervention **et** le témoin, avec la commande et la graine pour les regénérer.
- La **validation** : la vérité injectée est retrouvée (ou l'écart est expliqué).
- La **question réelle** : un graphique ou une carte (L10) + le chiffre clé en une phrase.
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
| **Comment** | 1. Va à un **vrai** arrêt de Lomé aux heures de vraie utilisation, avec l'écran `/ecran` ouvert sur un téléphone ou une tablette. 2. Demande poliment, explique le projet en une phrase (« un écran qui serait sur l'abri »), **demande le consentement**. 3. Montre l'écran **sans expliquer** : « que comprenez-vous ? ». 4. Note mot pour mot. 5. Pas de photo de visage sans accord écrit. |
| **Quand** | Début de semaine 4 (il reste le temps d'ajuster). |
| **Où** | Un vrai arrêt (le même que celui que tu simules, idéalement). Dépôt : `docs/retours_usagers.md` (anonymisé). |
| **Exemple** | « Vendeuse, 40 ans : "Orange, c'est quand le bus est en retard ?" → la couleur air et l'info bus se mélangent → on ajoute un pictogramme poumon à côté de la couleur. » |

<div class="done" markdown>**C'est fini quand…** tu as au moins 5 retours et **une** modification faite grâce à eux.</div>
<div class="trap" markdown>**Piège :** interroger seulement des camarades de promo. Ils savent déjà tout ; ils ne sont pas tes usagers.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L12 · La démo reproductible et la vidéo de secours</h3><span class="when">S4 · mardi-jeudi · 4 h</span></div>

| | |
|---|---|
| **Pourquoi** | Pour que ton projet **survive** à toi : un autre étudiant, un élu ou un partenaire doit pouvoir le relancer. Et pour que la soutenance ne dépende pas du Wi-Fi du jour J. |
| **Quoi** | 1) Un `README.md` avec « Lancer la démo en 5 commandes ». 2) Le simulateur réglé sur ton lieu, avec une **graine** (pour rejouer à l'identique) et le mode `--hors-ligne` (pour rejouer sans Internet). 3) Une **vidéo de 2 min** : le vrai lieu filmé → la trame qui arrive → l'écran qui change → un usager qui réagit. |
| **Comment** | 1. Demande à quelqu'un d'une **autre équipe** de suivre ton README sur son PC (Windows **et** Linux si possible), **sans ton aide**. 2. Note où il bloque, corrige. 3. Filme le vrai arrêt, puis l'écran pendant `--pm25 45`. 4. Ajoute des sous-titres, dont « données simulées » quand c'est le cas. |
| **Quand** | Semaine 4, avant jeudi soir. |
| **Où** | Dépôt : `README.md`, `demo/` (script + données), lien vers la vidéo dans le README. |
| **Exemple** | Dans le patron : `simulateur/simulateur.py --hors-ligne --graine 42` rejoue tout le terrain, `backend/demo.sh` le fait avec `curl` seul, et `pytest -q` vérifie backend **et** simulateur sans réseau ni clé d'API. |

<div class="done" markdown>**C'est fini quand…** quelqu'un d'une autre équipe a relancé ta démo **seul** en moins de 15 minutes.</div>
<div class="trap" markdown>**Piège :** « chez moi ça marche ». Si ça ne marche que sur ton PC, ce n'est pas reproductible.</div>
</div>

<div class="card" markdown>
<div class="card-head"><h3>L13 · La soutenance (15 min + 5 min de questions)</h3><span class="when">S4 · vendredi</span></div>

| | |
|---|---|
| **Pourquoi** | Pour **convaincre** : un jury, un élu, un financeur. Un bon projet mal raconté ne sera jamais déployé. |
| **Quoi** | 10 à 12 slides maximum + démo live + vidéo de secours prête. Une histoire en 4 temps : **Pourquoi / Démo / Résultats / Suite**. |
| **Comment** | 2 min : l'usager, le lieu, le problème (une photo du terrain !). 6 min : la démo des deux boucles. 4 min : la validation, le chiffre clé réel, les limites, **ce qui est simulé**. 3 min : ce que disent les usagers, et le matériel qu'il faudrait pour passer au réel (avec son coût). **Répétez 2 fois, chronomètre en main.** |
| **Quand** | Vendredi de la semaine 4. Répétitions mercredi et jeudi. |
| **Où** | Salle de soutenance. Dépôt : `docs/soutenance.pdf`. |
| **Exemple** | Ouverture : « 7h40, Grand Marché, 36 °C ressentis. Mme A. attend depuis 20 minutes… ». Clôture : « 4 h par jour au-dessus de 38 °C ressentis ; notre chaîne est validée sur 30 jours simulés. Avec deux nœuds capteurs (de l'ordre de 60 000 FCFA au total), on mesurera le vrai effet du toit au Grand Marché. » |

<div class="done" markdown>**C'est fini quand…** vous tenez dans les 15 min, chaque membre parle, et la vidéo de secours est sur une clé **et** en ligne.</div>
<div class="trap" markdown>**Piège :** passer 10 minutes sur l'architecture technique, ou cacher que c'est simulé. Le jury veut voir **une décision changer** et savoir **ce qui est vrai**.</div>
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
├── simulateur/              ← terrain virtuel : capteurs, bus, passerelle
├── backend/                 ← API, base de données, écran, tests
├── firmware/ · hardware/    ← (vides ce mois-ci : pour le jour où le matériel arrive)
├── data/
│   ├── README.md            ← L9 · description des colonnes
│   └── mesures_*.csv        ← L9
├── analysis/                ← L10 · scripts, notebooks
├── demo/                    ← L12 · données et script de démonstration
└── docs/
    ├── canevas.md / .jpg    ← L1
    ├── matrice_boucle.md    ← L2
    ├── roles.md             ← L3
    ├── flux.png · budget.md ← L5
    ├── capteur_virtuel.md   ← L6
    ├── terrain/             ← L6 · photos du vrai lieu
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
| **Les deux boucles, de bout en bout** | Chaude : trame → écran en secondes. Froide : historique → décision. Les 6 maillons tiennent 48 h, coupures comprises. | L2, L5, L6, L7, L12 | 25 |
| **Données honnêtes** | Réel et simulé **toujours étiquetés**, témoin, vérité du simulateur retrouvée, trous expliqués, rien de « nettoyé ». | L6, L8, L9 | 20 |
| **Analyse froide et conclusions** | Le graphique répond à la question, avec ses limites. | L10 | 20 |
| **Code, dépôt, communication** | Dépôt rangé, README qui marche, soutenance claire et dans les temps. | L3, L4, L12, L13 | 15 |

## « Je suis bloqué ! »

| Situation | Que faire, tout de suite |
|---|---|
| Le simulateur affiche « refuse (401) ». | La clé d'API du simulateur et celle du backend diffèrent : même variable `API_KEY` dans les deux terminaux. |
| Le simulateur affiche « backend injoignable : messages mis en tampon ». | Le backend est arrêté ou l'adresse est fausse (`--api`). Rien n'est perdu : les trames repartent au retour. |
| Open-Meteo ne répond pas (pas d'Internet). | **Règle des 48 h** : `--hors-ligne` (météo synthétique) et avance sur les autres maillons. Note-le dans L7. |
| J'ai dépassé le quota Open-Meteo. | Refais L5 : allonge le cache, interroge moins d'abris. C'est ton « duty-cycle ». |
| Les valeurs sont bizarres. | Compare la trame à la réponse **brute** d'Open-Meteo (URL dans le navigateur). Vérifie les coordonnées (latitude ↔ longitude inversées ?). |
| <span class="off">Mon capteur ne renvoie rien / la batterie se vide.</span> | <span class="off">Pour le jour où le matériel arrive : voir le dossier technique, section 4.</span> |
| Je n'ai pas de témoin. | Un témoin imparfait vaut mieux que rien : même capteur, autre site, ou même site **avant / après** l'intervention. Dis-le dans les limites. |
| Mon équipe ne s'entend pas. | Revenez à la phrase-projet (L1) : la bonne décision est celle qui sert l'usager. Si ça bloque encore : l'encadrant. |
| On est en retard sur le jalon. | Réduisez le **périmètre**, pas la **qualité** : un seul capteur, un seul site, mais une boucle **complète** et **vraie**. |
| Le LLM invente des réponses. | Le code calcule, le LLM verbalise. Donne-lui **uniquement** des faits vérifiés (JSON), comme dans l'Assistant Citoyen. |

## Les règles du terrain

<div class="grid2" markdown>
<div class="callout" markdown>
**⚡ Sécurité.** <span class="off">Batteries lithium, boîtier fermé.</span> À un vrai arrêt : prudence au bord de la route, on va à deux, on se présente, on ne laisse **jamais** un PC ou un téléphone sans surveillance.
</div>
<div class="callout" markdown>
**🔒 Données personnelles.** Position, visage, voix = données personnelles. **Consentement**, minimisation, anonymisation. Rien en clair dans le dépôt.
</div>
<div class="callout" markdown>
**🩺 Honnêteté des données.** Les seuils sont **pédagogiques**. Open-Meteo est un **modèle**, pas une mesure à l'arrêt. Tout ce qui est simulé est **étiqueté**. On ne dit jamais qu'un air est « sans danger ».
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
| **Lieu** exact (GPS, ombre/soleil) | |
| **Environnement externe** (chaleur, poussière, foule, coupures…) | |
| **Énergie** (matériel prévu → ce mois-ci) | |
| **Capteur** (matériel prévu → source réelle ou simulée) | |
| **Transmission** (matériel prévu → ce mois-ci) | |
| **Modèle** | |
| **Trigger chaud** (seuil → action immédiate) | |
| **Action chaude** | |
| **Question froide** (à trancher en 1 mois) | |
| **Témoin** | |
| **Vérité à retrouver** (validation du simulateur) | |
| **Succès** : quel chiffre réel dans un mois ? | |

</div>

<div class="callout amber" markdown>
**Ta phrase-projet :** « À ______________, ______________ décide mieux de ______________ parce que notre artefact mesure ______________ et déclenche ______________. Dans un mois, nous prouverons ______________ en le comparant à ______________. »
</div>

<div class="callout leaf" markdown>
**Le mot de la fin.** Dans un mois, quelque part dans Lomé, quelqu'un décidera mieux grâce à toi. Ce n'est pas une promesse : c'est un **jalon**. Bon terrain ! 🌍
</div>
