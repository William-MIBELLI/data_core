-----------------------
-- SCHEMAS
-----------------------
CREATE SCHEMA IF NOT EXISTS dwh;
CREATE SCHEMA IF NOT EXISTS dm_commercial;
CREATE SCHEMA IF NOT EXISTS dm_exploitation;

-----------------------
-- DIMENSIONS (KIMBALL)
-----------------------

-- SCD Type 2 : plusieurs versions possibles pour un même client_id
CREATE TABLE IF NOT EXISTS dwh.dim_client (
  client_sk   SERIAL PRIMARY KEY,
  client_id   INTEGER NOT NULL,
  code        VARCHAR(30) NOT NULL,
  nom         VARCHAR(100) NOT NULL,
  secteur     VARCHAR(100),
  date_debut  DATE NOT NULL DEFAULT CURRENT_DATE,
  date_fin    DATE,
  est_courant BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS dwh.dim_site (
  site_sk           SERIAL PRIMARY KEY,
  entrepot_id       INTEGER UNIQUE NOT NULL,
  code              VARCHAR(20) NOT NULL,
  nom               VARCHAR(100) NOT NULL,
  ville             VARCHAR(100) NOT NULL,
  capacite_palettes INTEGER
);

CREATE TABLE IF NOT EXISTS dwh.dim_produit (
  produit_sk          SERIAL PRIMARY KEY,
  produit_id          INTEGER UNIQUE NOT NULL,
  sku                 VARCHAR(20) NOT NULL,
  libelle             VARCHAR(150) NOT NULL,
  categorie           VARCHAR(50),
  poids_kg            DOUBLE PRECISION,
  temperature_dirigee BOOLEAN DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS dwh.dim_transporteur (
  transporteur_sk SERIAL PRIMARY KEY,
  transporteur_id INTEGER UNIQUE NOT NULL,
  nom             VARCHAR(100) NOT NULL,
  contact_hash    VARCHAR(64)
);

-- Ligne sentinelle Kimball ("Unknown member") pour les expéditions historiques sans transporteur
INSERT INTO dwh.dim_transporteur (transporteur_sk, transporteur_id, nom, contact_hash)
VALUES (0, 0, 'Non renseigne', NULL)
ON CONFLICT (transporteur_id) DO NOTHING;

CREATE TABLE IF NOT EXISTS dwh.dim_temps (
  temps_sk      INTEGER PRIMARY KEY, -- Format YYYYMMDD (ex: 20260115)
  date_complete DATE UNIQUE NOT NULL,
  jour          INTEGER NOT NULL,
  mois          INTEGER NOT NULL,
  trimestre     VARCHAR(5) NOT NULL,
  annee         INTEGER NOT NULL,
  jour_semaine  VARCHAR(20),
  mois_nom      VARCHAR(20),
  est_weekend   BOOLEAN NOT NULL DEFAULT FALSE
);

-----------------------
-- TABLES DE FAITS
-----------------------

CREATE TABLE IF NOT EXISTS dwh.fait_commande (
  id               SERIAL PRIMARY KEY,
  commande_id      INTEGER NOT NULL,
  client_sk        INTEGER NOT NULL REFERENCES dwh.dim_client(client_sk),
  produit_sk       INTEGER NOT NULL REFERENCES dwh.dim_produit(produit_sk),
  site_sk          INTEGER NOT NULL REFERENCES dwh.dim_site(site_sk),
  date_commande_sk INTEGER NOT NULL REFERENCES dwh.dim_temps(temps_sk),
  quantite         INTEGER NOT NULL,
  poids_total_kg   DOUBLE PRECISION,
  statut           VARCHAR(30)
);

CREATE TABLE IF NOT EXISTS dwh.fait_expedition (
  id                       SERIAL PRIMARY KEY,
  source                   VARCHAR(20) NOT NULL CHECK (source IN ('historique', 'fluxpro')),
  commande_id              INTEGER,
  tracking_number          VARCHAR(100),
  client_sk                INTEGER NOT NULL REFERENCES dwh.dim_client(client_sk),
  site_sk                  INTEGER NOT NULL REFERENCES dwh.dim_site(site_sk),
  transporteur_sk          INTEGER NOT NULL REFERENCES dwh.dim_transporteur(transporteur_sk),
  date_expedition_sk       INTEGER NOT NULL REFERENCES dwh.dim_temps(temps_sk),
  date_livraison_prevue_sk INTEGER REFERENCES dwh.dim_temps(temps_sk),
  date_livraison_reelle_sk INTEGER REFERENCES dwh.dim_temps(temps_sk),
  categorie_produit        VARCHAR(50),
  statut                   VARCHAR(50),
  delai_livraison_jour     INTEGER,
  poids_kg                 DOUBLE PRECISION,
  cout_transport_eur       DOUBLE PRECISION,
  est_a_lheure             BOOLEAN
);

CREATE TABLE IF NOT EXISTS dwh.fait_stock (
  id          SERIAL PRIMARY KEY,
  produit_sk  INTEGER NOT NULL REFERENCES dwh.dim_produit(produit_sk),
  site_sk     INTEGER NOT NULL REFERENCES dwh.dim_site(site_sk),
  client_sk   INTEGER NOT NULL REFERENCES dwh.dim_client(client_sk),
  date_maj_sk INTEGER NOT NULL REFERENCES dwh.dim_temps(temps_sk),
  quantite    INTEGER NOT NULL
);

-----------------------
-- JOURNALISATION ETL & SLA (C16)
-----------------------

CREATE TABLE IF NOT EXISTS dwh.etl_logs (
  id           SERIAL PRIMARY KEY,
  run_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  table_name   VARCHAR(50) NOT NULL,
  rows_loaded  INTEGER NOT NULL,
  duration_sec DOUBLE PRECISION,
  status       VARCHAR(20) NOT NULL,
  message      TEXT
);

-----------------------
-- INDEX ANALYTIQUES
-----------------------

CREATE INDEX IF NOT EXISTS idx_dim_client_nat_courant ON dwh.dim_client(client_id, est_courant);

CREATE INDEX IF NOT EXISTS idx_fait_cmd_client ON dwh.fait_commande(client_sk);
CREATE INDEX IF NOT EXISTS idx_fait_cmd_site   ON dwh.fait_commande(site_sk);
CREATE INDEX IF NOT EXISTS idx_fait_cmd_date   ON dwh.fait_commande(date_commande_sk);

CREATE INDEX IF NOT EXISTS idx_fait_exp_client ON dwh.fait_expedition(client_sk);
CREATE INDEX IF NOT EXISTS idx_fait_exp_site   ON dwh.fait_expedition(site_sk);
CREATE INDEX IF NOT EXISTS idx_fait_exp_date   ON dwh.fait_expedition(date_expedition_sk);
CREATE INDEX IF NOT EXISTS idx_fait_exp_transp ON dwh.fait_expedition(transporteur_sk);

CREATE INDEX IF NOT EXISTS idx_fait_stk_site   ON dwh.fait_stock(site_sk);
CREATE INDEX IF NOT EXISTS idx_fait_stk_prod   ON dwh.fait_stock(produit_sk);
CREATE INDEX IF NOT EXISTS idx_fait_stk_date   ON dwh.fait_stock(date_maj_sk);

-----------------------
-- DATAMART COMMERCIAL (C14)
-----------------------

CREATE OR REPLACE VIEW dm_commercial.v_commandes AS
SELECT
  fc.id,
  fc.commande_id,
  c.code AS client_code,
  c.nom AS client,
  c.secteur,
  p.sku,
  p.libelle AS produit,
  p.categorie,
  s.code AS site_code,
  s.nom AS site,
  s.ville AS site_ville,
  dt.date_complete AS date_commande,
  dt.jour,
  dt.mois,
  dt.mois_nom,
  dt.trimestre,
  dt.annee,
  fc.quantite,
  fc.poids_total_kg,
  fc.statut
FROM dwh.fait_commande AS fc
JOIN dwh.dim_client AS c ON fc.client_sk = c.client_sk
JOIN dwh.dim_produit AS p ON fc.produit_sk = p.produit_sk
JOIN dwh.dim_site AS s ON fc.site_sk = s.site_sk
JOIN dwh.dim_temps AS dt ON fc.date_commande_sk = dt.temps_sk;

CREATE OR REPLACE VIEW dm_commercial.v_expeditions_clients AS
SELECT
  fe.id,
  fe.source,
  c.code AS client_code,
  c.nom AS client,
  c.secteur,
  s.nom AS site,
  s.ville AS site_ville,
  de.date_complete AS date_expedition,
  de.mois,
  de.mois_nom,
  de.trimestre,
  de.annee,
  fe.categorie_produit,
  fe.statut,
  fe.delai_livraison_jour,
  fe.poids_kg,
  fe.cout_transport_eur,
  fe.est_a_lheure
FROM dwh.fait_expedition AS fe
JOIN dwh.dim_client AS c ON fe.client_sk = c.client_sk
JOIN dwh.dim_site AS s ON fe.site_sk = s.site_sk
JOIN dwh.dim_temps AS de ON fe.date_expedition_sk = de.temps_sk;

-----------------------
-- DATAMART EXPLOITATION (C14)
-----------------------

CREATE OR REPLACE VIEW dm_exploitation.v_expeditions AS
SELECT
  fe.id,
  fe.source,
  fe.commande_id,
  fe.tracking_number,
  c.nom AS client,
  s.code AS site_code,
  s.nom AS site,
  s.ville AS site_ville,
  t.nom AS transporteur,
  de.date_complete AS date_expedition,
  de.mois AS mois_expedition,
  de.trimestre AS trimestre_expedition,
  de.annee AS annee_expedition,
  dp.date_complete AS date_livraison_prevue,
  dr.date_complete AS date_livraison_reelle,
  fe.categorie_produit,
  fe.statut,
  fe.delai_livraison_jour,
  fe.poids_kg,
  fe.cout_transport_eur,
  fe.est_a_lheure
FROM dwh.fait_expedition AS fe
JOIN dwh.dim_client AS c ON fe.client_sk = c.client_sk
JOIN dwh.dim_site AS s ON fe.site_sk = s.site_sk
JOIN dwh.dim_transporteur AS t ON fe.transporteur_sk = t.transporteur_sk
JOIN dwh.dim_temps AS de ON fe.date_expedition_sk = de.temps_sk
LEFT JOIN dwh.dim_temps AS dp ON fe.date_livraison_prevue_sk = dp.temps_sk
LEFT JOIN dwh.dim_temps AS dr ON fe.date_livraison_reelle_sk = dr.temps_sk;

CREATE OR REPLACE VIEW dm_exploitation.v_stocks AS
SELECT
  fs.id,
  c.nom AS client,
  p.sku,
  p.libelle AS produit,
  p.categorie,
  p.temperature_dirigee,
  s.code AS site_code,
  s.nom AS site,
  s.ville AS site_ville,
  s.capacite_palettes,
  dt.date_complete AS date_maj,
  dt.mois,
  dt.trimestre,
  dt.annee,
  fs.quantite
FROM dwh.fait_stock AS fs
JOIN dwh.dim_produit AS p ON fs.produit_sk = p.produit_sk
JOIN dwh.dim_site AS s ON fs.site_sk = s.site_sk
JOIN dwh.dim_client AS c ON fs.client_sk = c.client_sk
JOIN dwh.dim_temps AS dt ON fs.date_maj_sk = dt.temps_sk;

CREATE OR REPLACE VIEW dm_exploitation.v_etl_sla AS
SELECT
  id,
  run_at,
  table_name,
  rows_loaded,
  duration_sec,
  status,
  message
FROM dwh.etl_logs
ORDER BY run_at DESC;

-----------------------
-- DROITS D'ACCES PAR DATAMART (C14)
-----------------------

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'role_commercial') THEN
    CREATE ROLE role_commercial NOLOGIN;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'role_exploitation') THEN
    CREATE ROLE role_exploitation NOLOGIN;
  END IF;
END $$;

GRANT USAGE ON SCHEMA dm_commercial TO role_commercial;
GRANT SELECT ON ALL TABLES IN SCHEMA dm_commercial TO role_commercial;

GRANT USAGE ON SCHEMA dm_exploitation TO role_exploitation;
GRANT SELECT ON ALL TABLES IN SCHEMA dm_exploitation TO role_exploitation;
