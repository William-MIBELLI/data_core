# C2 — Topographie des Données d'Omega Logistics

---

## 1. Glossaire métier (Sémantique)

| Terme métier / data | Définition chez Omega Logistics |
|---|---|
| **3PL (Third-Party Logistics)** | Prestataire logistique prenant en charge l'entreposage, la préparation de commandes et le transport pour le compte de clients tiers. |
| **WMS (FluxPro)** | *Warehouse Management System* : logiciel de gestion des entrepôts (stocks, commandes, lignes de commande, expéditions). |
| **TMS (TransFlow)** | *Transport Management System* : logiciel de planification des tournées, véhicules, chauffeurs et suivi des livraisons. |
| **Site / Entrepôt** | Plateforme logistique exploitée par Omega Logistics (Lyon `LYO`, Lille `LIL`, Marseille `MAR`) disposant d'une capacité en palettes. |
| **Client** | Donneur d'ordre externe (NordDrive `NORD`, FreshMarket `FRSH`, MedioTex `MEDI`). |
| **SKU (Stock Keeping Unit)** | Identifiant alphanumérique unique d'une référence produit dans le catalogue WMS. |
| **Expédition** | Envoi d'une commande préparée depuis un entrepôt, identifié par un `tracking_number` unique (côté WMS FluxPro). |
| **Livraison** | Événement terrain de remise du colis au destinataire au sein d'une tournée (côté TMS TransFlow & portail transporteur). Relation **1-à-1** avec une expédition sur `tracking_number`. |
| **Tournée** | Trajet planifié d'un véhicule et d'un chauffeur pour un transporteur à une date donnée, regroupant plusieurs livraisons. |
| **Taux de service (OTD)** | *On-Time Delivery* : pourcentage d'expéditions livrées dans les délais prévus (`est_a_lheure = TRUE`). |
| **Surrogate Key (`*_sk`)** | Clé technique de substitution (`SERIAL` ou `YYYYMMDD`) dans le Data Warehouse, indépendante des IDs sources et indispensable au SCD Type 2. |
| **SCD Type 2** | *Slowly Changing Dimension* de type 2 (Kimball) : historisation complète des changements d'un attribut dimensionnel via `date_debut`, `date_fin` et `est_courant`. |

---

## 2. Inventaire des 5 sources de données (C8)

| # | Source | Catégorie C8 | Format & Protocole | Tables / Fichiers | Volumétrie estimée | Fréquence | Anomalies & traitements Silver |
|---|---|---|---|---|---|---|---|
| **1** | **FluxPro** | SGBD relationnel | PostgreSQL (`fluxpro_source`, `COPY TO STDOUT` CSV) | 7 tables : `entrepots`, `clients`, `produits`, `commandes`, `lignes_commande`, `expeditions`, `stocks` | ~1 500 lignes | Quotidienne | Vérification typage, exclusion colonne technique `ingestion_date`, export Parquet. |
| **2** | **TransFlow API** | Service web (API REST) | HTTP/JSON (`X-API-Key`, pagination) | `transporteurs`, `tournees`, `livraisons` | ~300–600 objets | Quotidienne | Pseudonymisation SHA-256 (`contact`, `chauffeur`), extraction ville uniquement (`ville_livraison`), dédoublonnage avec scraping. |
| **3** | **Portail transporteur** | Page web (Scraping) | HTML parsé (`BeautifulSoup4`) | `/portail-transporteur/colis` + pages détail | ~100–300 colis | Quotidienne | Fusion `UNION ALL BY NAME` avec API TransFlow, dédoublonnage `QUALIFY ROW_NUMBER()` (priorité API > scraping), gestion `NULLIF('-', ...)` sur heures. |
| **4** | **Fichiers clients** | Fichiers plats hétérogènes | CSV (`fixtures/clients_fichiers/*.csv`) | `norddrive`, `freshmarket`, `mediotex` | ~300–500 lignes | Quotidienne | Harmonisation schémas, 3 formats de dates (`try_strptime`), conversion `poids_g -> poids_kg`, `OUI/NON -> BOOLEAN`, suppression doublons et lignes corrompues (`quantite <= 0`). |
| **5** | **Historique expéditions** | Système volumineux / analytique | CSV (`omega_historique_expeditions.csv`) | 1 fichier consolidé (2022–2026) | **25 000 lignes** | Initiale / incrémentale | Typage strict, normalisation statuts, stockage Parquet **partitionné par `annee`** (`PARTITION_BY (annee)`). |

---

## 3. Modèles de données

### 3.1 Modèle relationnel MERISE — Base `staging_db` (C11, 12 tables)

```mermaid
erDiagram
    ENTREPOTS ||--o{ COMMANDES : "expedie"
    ENTREPOTS ||--o{ STOCKS : "stocke"
    ENTREPOTS ||--o{ HISTORIQUE : "concerne"
    ENTREPOTS ||--o{ COMMANDES_CLIENTS : "traite"

    CLIENTS ||--o{ PRODUITS : "possede"
    CLIENTS ||--o{ COMMANDES : "passe"
    CLIENTS ||--o{ HISTORIQUE : "concerne"
    CLIENTS ||--o{ COMMANDES_CLIENTS : "envoie"

    PRODUITS ||--o{ LIGNES_COMMANDE : "figure_dans"
    PRODUITS ||--o{ STOCKS : "inventorie"
    PRODUITS ||--o{ COMMANDES_CLIENTS : "reference"

    COMMANDES ||--o{ LIGNES_COMMANDE : "contient"
    COMMANDES ||--o{ EXPEDITIONS : "genere"

    TRANSPORTEURS ||--o{ TOURNEES : "opere"
    TOURNEES ||--o{ LIVRAISONS : "comprend"
    LIVRAISONS ||--o| EXPEDITIONS : "suit_1a1_tracking"
```

### 3.2 Modèle dimensionnel en étoile Kimball — Entrepôt `omega_bi` (C13)

```mermaid
erDiagram
    DIM_CLIENT {
        serial client_sk PK
        int client_id
        varchar code
        varchar nom
        varchar secteur
        date date_debut
        date date_fin
        bool est_courant
    }
    DIM_SITE {
        serial site_sk PK
        int entrepot_id UK
        varchar code
        varchar nom
        varchar ville
        int capacite_palettes
    }
    DIM_PRODUIT {
        serial produit_sk PK
        int produit_id UK
        varchar sku
        varchar libelle
        varchar categorie
        float poids_kg
        bool temperature_dirigee
    }
    DIM_TRANSPORTEUR {
        serial transporteur_sk PK
        int transporteur_id UK
        varchar nom
        varchar contact_hash
    }
    DIM_TEMPS {
        int temps_sk PK
        date date_complete UK
        int jour
        int mois
        varchar trimestre
        int annee
        bool est_weekend
    }
    FAIT_EXPEDITION {
        serial id PK
        varchar source
        int client_sk FK
        int site_sk FK
        int transporteur_sk FK
        int date_expedition_sk FK
        int delai_livraison_jour
        float poids_kg
        float cout_transport_eur
        bool est_a_lheure
    }
    FAIT_COMMANDE {
        serial id PK
        int commande_id
        int client_sk FK
        int produit_sk FK
        int site_sk FK
        int date_commande_sk FK
        int quantite
        float poids_total_kg
    }
    FAIT_STOCK {
        serial id PK
        int produit_sk FK
        int site_sk FK
        int client_sk FK
        int date_maj_sk FK
        int quantite
    }

    DIM_CLIENT ||--o{ FAIT_EXPEDITION : ""
    DIM_SITE ||--o{ FAIT_EXPEDITION : ""
    DIM_TRANSPORTEUR ||--o{ FAIT_EXPEDITION : ""
    DIM_TEMPS ||--o{ FAIT_EXPEDITION : ""

    DIM_CLIENT ||--o{ FAIT_COMMANDE : ""
    DIM_PRODUIT ||--o{ FAIT_COMMANDE : ""
    DIM_SITE ||--o{ FAIT_COMMANDE : ""
    DIM_TEMPS ||--o{ FAIT_COMMANDE : ""

    DIM_PRODUIT ||--o{ FAIT_STOCK : ""
    DIM_SITE ||--o{ FAIT_STOCK : ""
    DIM_CLIENT ||--o{ FAIT_STOCK : ""
    DIM_TEMPS ||--o{ FAIT_STOCK : ""
```

---

## 4. Traitements, flux et modalités d'accès

| Couche | Stockage / Interface | Format | Qui y accède ? | Modalité d'accès |
|---|---|---|---|---|
| **Bronze (Raw)** | SeaweedFS S3 (`s3://bronze/`) | CSV / JSON bruts partitionnés `ingestion_date=YYYY-MM-DD` | Data Engineers / Airflow uniquement | Clé S3 (`S3_ACCESS_KEY` / `S3_SECRET_KEY`), rétention 30j |
| **Silver (Cleaned)** | SeaweedFS S3 (`s3://silver/`) | Apache Parquet (compressé, colonnaire) | Data Engineers / DuckDB / Airflow | Clé S3, lecture via DuckDB `httpfs` |
| **Staging (ODS)** | PostgreSQL (`staging_db`) | 12 tables relationnelles MERISE | Airflow, API FastAPI, `postgres_fdw` | Connexion Postgres dédiée (`DATABASE_URL`) |
| **Omega Data API** | FastAPI (`:8000`, OpenAPI `/docs`) | JSON (REST) | Équipes BI, Data Science, Exploitation | **JWT OAuth2 (`Bearer`) + RBAC 3 rôles** (`ADMIN`, `BI`, `ANALYSTE`) |
| **OMEGA BI (DWH)** | PostgreSQL (`omega_bi`) | Schéma `dwh` + Datamarts `dm_commercial`, `dm_exploitation` | Direction, Commerciaux, Exploitation, Data Analysts | **Metabase (`:3000`)** + rôles PostgreSQL (`role_commercial`, `role_exploitation`) |
