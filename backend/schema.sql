-- schema.sql - Base froide Abri Bus Intelligent (SQLite >= 3.31)
PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- ---------------------------------------------------------------
-- 1. Abris : le referentiel spatial (plan d'experience appariee)
-- ---------------------------------------------------------------
CREATE TABLE IF NOT EXISTS abris_bus (
  id                 TEXT PRIMARY KEY,              -- ex. 'ABRI-01'
  nom                TEXT NOT NULL,
  quartier           TEXT,
  latitude           REAL NOT NULL CHECK (latitude  BETWEEN -90  AND 90),
  longitude          REAL NOT NULL CHECK (longitude BETWEEN -180 AND 180),
  statut             TEXT NOT NULL CHECK (statut IN ('vegetalise','temoin')),
  hauteur_capteur_m  REAL NOT NULL DEFAULT 1.7,     -- hauteur de respiration
  ligne_principale   TEXT,
  date_installation  TEXT,
  actif              INTEGER NOT NULL DEFAULT 1 CHECK (actif IN (0,1))
);

-- ---------------------------------------------------------------
-- 2. Mesures : capteurs locaux, capteurs virtuels ET Open-Meteo dans la meme table
--    abri_id NULL autorise uniquement pour source = 'open-meteo'
--    'capteur_virtuel' = trame envoyee par simulateur/simulateur.py (atelier sans materiel)
-- ---------------------------------------------------------------
CREATE TABLE IF NOT EXISTS mesures_environnement (
  id                INTEGER PRIMARY KEY AUTOINCREMENT,
  abri_id           TEXT REFERENCES abris_bus(id) ON DELETE CASCADE,
  horodatage        TEXT NOT NULL,                  -- ISO 8601 UTC
  source            TEXT NOT NULL CHECK (source IN ('capteur_local','capteur_virtuel','open-meteo')),
  pm25              REAL,                           -- ug/m3
  pm10              REAL,
  temperature_c     REAL,
  humidite_pct      REAL,
  pression_hpa      REAL,
  temp_ressentie_c  REAL,
  precipitation_mm  REAL,                           -- Open-Meteo
  proba_pluie_pct   REAL,                           -- Open-Meteo (prochaine heure)
  rssi              INTEGER,                        -- qualite radio LoRa
  snr               REAL,
  seq               INTEGER,                        -- numero de trame du noeud
  CHECK (abri_id IS NOT NULL OR source = 'open-meteo')
);
CREATE INDEX IF NOT EXISTS idx_mes_abri_ts ON mesures_environnement (abri_id, horodatage);
CREATE INDEX IF NOT EXISTS idx_mes_ts      ON mesures_environnement (horodatage);

-- ---------------------------------------------------------------
-- 3. Positions du bus (telephone du chauffeur)
-- ---------------------------------------------------------------
CREATE TABLE IF NOT EXISTS positions_bus (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  bus_id      TEXT NOT NULL,
  ligne       TEXT,
  horodatage  TEXT NOT NULL,                        -- ISO 8601 UTC
  latitude    REAL NOT NULL,
  longitude   REAL NOT NULL,
  vitesse_kmh REAL,
  cap_deg     REAL,                                 -- 0-360, optionnel
  precision_m REAL
);
CREATE INDEX IF NOT EXISTS idx_pos_bus_ts ON positions_bus (bus_id, horodatage);

-- ---------------------------------------------------------------
-- 4. Trajets historiques : base du coefficient de retard sous pluie
-- ---------------------------------------------------------------
CREATE TABLE IF NOT EXISTS trajets_historiques (
  id                 INTEGER PRIMARY KEY AUTOINCREMENT,
  bus_id             TEXT NOT NULL,
  ligne              TEXT,
  abri_depart_id     TEXT REFERENCES abris_bus(id),
  abri_arrivee_id    TEXT REFERENCES abris_bus(id),
  ts_depart          TEXT NOT NULL,
  ts_arrivee         TEXT NOT NULL,
  duree_sec          INTEGER NOT NULL CHECK (duree_sec > 0),
  distance_m         REAL    NOT NULL CHECK (distance_m > 0),
  precip_mm_h        REAL    NOT NULL DEFAULT 0,    -- intensite moyenne pendant le trajet
  classe_pluie       TEXT GENERATED ALWAYS AS (
      CASE WHEN precip_mm_h < 0.1 THEN 'sec'
           WHEN precip_mm_h < 2.5 THEN 'faible'
           WHEN precip_mm_h < 7.6 THEN 'moderee'
           ELSE 'forte' END) VIRTUAL
);
CREATE INDEX IF NOT EXISTS idx_traj_classe ON trajets_historiques (classe_pluie);

-- ---------------------------------------------------------------
-- 5. Cache des evenements (Cas 2)
-- ---------------------------------------------------------------
CREATE TABLE IF NOT EXISTS evenements (
  id         TEXT PRIMARY KEY,
  titre      TEXT NOT NULL,
  lieu       TEXT,
  latitude   REAL,
  longitude  REAL,
  debut      TEXT NOT NULL,
  fin        TEXT,
  categorie  TEXT,
  couvert    INTEGER NOT NULL DEFAULT 0 CHECK (couvert IN (0,1)),
  prix       TEXT,
  url        TEXT,
  maj        TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_evt_debut ON evenements (debut);

-- ---------------------------------------------------------------
-- VUES (boucle froide)
-- ---------------------------------------------------------------
-- Coefficient de retard par classe de pluie = (sec/m en pluie) / (sec/m par temps sec)
CREATE VIEW IF NOT EXISTS v_coeff_pluie AS
WITH par_classe AS (
  SELECT classe_pluie, COUNT(*) AS n, AVG(duree_sec * 1.0 / distance_m) AS sec_par_m
  FROM trajets_historiques GROUP BY classe_pluie
), ref AS (
  SELECT sec_par_m AS ref FROM par_classe WHERE classe_pluie = 'sec'
)
SELECT p.classe_pluie, p.n, ROUND(p.sec_par_m / r.ref, 3) AS coeff_retard
FROM par_classe p, ref r;

-- Derniere mesure locale de chaque abri
CREATE VIEW IF NOT EXISTS v_derniere_mesure AS
SELECT m.*
FROM mesures_environnement m
JOIN (SELECT abri_id, MAX(horodatage) AS mx
      FROM mesures_environnement WHERE source IN ('capteur_local','capteur_virtuel') GROUP BY abri_id) l
  ON m.abri_id = l.abri_id AND m.horodatage = l.mx
WHERE m.source IN ('capteur_local','capteur_virtuel');

-- Effet ilot de fraicheur : ecart horaire vegetalise - temoin
CREATE VIEW IF NOT EXISTS v_effet_vegetal AS
WITH h AS (
  SELECT a.statut, substr(m.horodatage, 1, 13) AS heure,
         AVG(m.temperature_c) AS t, AVG(m.pm25) AS pm25
  FROM mesures_environnement m JOIN abris_bus a ON a.id = m.abri_id
  WHERE m.source IN ('capteur_local','capteur_virtuel')
  GROUP BY a.statut, substr(m.horodatage, 1, 13)
)
SELECT v.heure,
       ROUND(v.t   - t.t,   2) AS delta_temp_c,     -- negatif = plus frais
       ROUND(v.pm25 - t.pm25, 2) AS delta_pm25
FROM h v JOIN h t ON v.heure = t.heure
WHERE v.statut = 'vegetalise' AND t.statut = 'temoin';

-- ---------------------------------------------------------------
-- DONNEES D'AMORCAGE : 3 abris pilotes (coordonnees INDICATIVES,
-- a relever au GPS sur place avant la collecte reelle)
-- ---------------------------------------------------------------
INSERT OR IGNORE INTO abris_bus (id, nom, quartier, latitude, longitude, statut, ligne_principale) VALUES
 ('ABRI-01', 'Campus Universite - abri vegetalise', 'Campus',      6.1725, 1.2135, 'vegetalise', 'L1'),
 ('ABRI-02', 'Campus Universite - abri temoin',     'Campus',      6.1721, 1.2141, 'temoin',     'L1'),
 ('ABRI-03', 'Grand Marche',                        'Centre-ville', 6.1297, 1.2205, 'temoin',     'L1');
