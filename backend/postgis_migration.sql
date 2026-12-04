CREATE EXTENSION IF NOT EXISTS postgis;
ALTER TABLE abris_bus ADD COLUMN geom geography(Point, 4326);
UPDATE abris_bus SET geom = ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)::geography;
CREATE INDEX idx_abris_geom ON abris_bus USING GIST (geom);

-- Abri le plus proche d'un usager (lon 1.2228, lat 6.1319) avec distance en metres
SELECT id, nom,
       ST_Distance(geom, ST_SetSRID(ST_MakePoint(1.2228, 6.1319), 4326)::geography) AS distance_m
FROM abris_bus
ORDER BY geom <-> ST_SetSRID(ST_MakePoint(1.2228, 6.1319), 4326)::geography
LIMIT 1;
