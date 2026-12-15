
-----------------------
-- FLUXPRO
-----------------------

CREATE TABLE IF NOT EXISTS entrepots (
  id                  INTEGER PRIMARY KEY,
  code                VARCHAR(20) UNIQUE NOT NULL,
  nom                 VARCHAR(100) NOT NULL,
  ville               VARCHAR(100) NOT NULL,
  capacite_palettes   INTEGER
);

CREATE TABLE IF NOT EXISTS clients (
  id       INTEGER PRIMARY KEY,
  code     VARCHAR(30) UNIQUE NOT NULL,
  nom      VARCHAR(100) NOT NULL,
  secteur  VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS produits (
  id                    INTEGER PRIMARY KEY,
  sku                   VARCHAR(20) UNIQUE NOT NULL,
  libelle               VARCHAR(150) NOT NULL,
  client_id             INTEGER NOT NULL,
  categorie             VARCHAR(50),
  poids_kg              DECIMAL(6,2),
  temperature_dirigee   BOOLEAN,

  CONSTRAINT fk_client FOREIGN KEY (client_id) REFERENCES clients(id)
);

CREATE TABLE IF NOT EXISTS commandes (
  id             INTEGER PRIMARY KEY,
  client_id      INTEGER NOT NULL,
  entrepot_id    INTEGER NOT NULL,
  date_commande  DATE,
  statut         VARCHAR(30),

  CONSTRAINT fk_client FOREIGN KEY (client_id) REFERENCES clients(id),

  CONSTRAINT fk_entrepot FOREIGN KEY (entrepot_id) REFERENCES entrepots(id)
);

CREATE TABLE IF NOT EXISTS lignes_commande (
  id            INTEGER PRIMARY KEY,
  commande_id   INTEGER NOT NULL,
  produit_id    INTEGER NOT NULL,
  quantite      INTEGER,

  CONSTRAINT fk_commande FOREIGN KEY (commande_id) REFERENCES commandes(id),

  CONSTRAINT fk_produit FOREIGN KEY (produit_id) REFERENCES produits(id)
);

CREATE TABLE IF NOT EXISTS expeditions (
  id                       INTEGER PRIMARY KEY,
  commande_id              INTEGER NOT NULL,
  tracking_number          VARCHAR(20) UNIQUE NOT NULL,
  transporteur             VARCHAR(100),
  date_expedition          DATE,
  date_livraison_prevue    DATE,
  date_livraison_reelle    DATE,
  statut                   VARCHAR(30),

  CONSTRAINT fk_commande FOREIGN KEY (commande_id) REFERENCES commandes(id)
);

CREATE TABLE IF NOT EXISTS stocks (
  id            INTEGER PRIMARY KEY,
  entrepot_id   INTEGER NOT NULL,
  produit_id    INTEGER NOT NULL,
  quantite      INTEGER,
  date_maj      DATE,

  CONSTRAINT fk_entrepot FOREIGN KEY (entrepot_id) REFERENCES entrepots(id),

  CONSTRAINT fk_produit FOREIGN KEY (produit_id) REFERENCES produits(id)
);

-----------------------
-- TRANSFLOW
-----------------------

CREATE TABLE IF NOT EXISTS transporteurs (
  id INTEGER PRIMARY KEY,
  contact_hash VARCHAR(64) NOT NULL,
  nom VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS tournees (
  id INTEGER PRIMARY KEY,
  vehicule_id VARCHAR(50) NOT NULL,
  chauffeur_hash VARCHAR(64) NOT NULL,
  date_tournee DATE NOT NULL,
  transporteur_id INTEGER NOT NULL,

  CONSTRAINT fk_transporteur FOREIGN KEY (transporteur_id) REFERENCES transporteurs(id)
);

CREATE TABLE IF NOT EXISTS livraisons (
  id INTEGER,
  tournee_id INTEGER NOT NULL,
  statut VARCHAR(50) NOT NULL,
  tracking_number VARCHAR(100) PRIMARY KEY,
  ville_livraison VARCHAR(100) NOT NULL,
  heure_estimee TIME NOT NULL,
  heure_reelle TIME,
  source VARCHAR(10) NOT NULL CHECK(source IN ('api', 'scraping')),

  CONSTRAINT fk_tournee FOREIGN KEY (tournee_id) REFERENCES tournees(id)
);

-----------------------
-- HISTORIQUE
-----------------------

CREATE TABLE IF NOT EXISTS historique (
  id INTEGER PRIMARY KEY,
  categorie_produit VARCHAR(50) NOT NULL,
  date_expedition DATE NOT NULL,
  poids_kg DOUBLE PRECISION NOT NULL,
  delai_livraison_jour INTEGER NOT NULL,
  cout_transport_eur DOUBLE PRECISION NOT NULL,
  statut VARCHAR(20) NOT NULL,
  annee INTEGER NOT NULL,
  client_id INTEGER NOT NULL,
  entrepot_id INTEGER NOT NULL,

  CONSTRAINT fk_client FOREIGN KEY (client_id) REFERENCES clients(id),

  CONSTRAINT fk_entrepot FOREIGN KEY (entrepot_id) REFERENCES entrepots(id)
);


-----------------------
-- COMMANDES CLIENTS
-----------------------

CREATE TABLE IF NOT EXISTS commandes_clients (
  id SERIAL PRIMARY KEY,
  ref_commande VARCHAR(50) NOT NULL,
  date_commande DATE NOT NULL,
  produit_id INTEGER NOT NULL,
  libelle VARCHAR(100) NOT NULL,
  quantite INTEGER NOT NULL CHECK (quantite > 0),
  entrepot_id INTEGER NOT NULL,
  client_id INTEGER NOT NULL,
  poids_kg DOUBLE PRECISION,
  chaine_froid_requise BOOLEAN,

  CONSTRAINT fk_produit FOREIGN KEY (produit_id) REFERENCES produits(id),

  CONSTRAINT fk_entrepot FOREIGN KEY (entrepot_id) REFERENCES entrepots(id),

  CONSTRAINT fk_client FOREIGN KEY (client_id) REFERENCES clients(id)
);