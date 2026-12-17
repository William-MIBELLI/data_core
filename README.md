# DATA CORE — Refonte de l'infrastructure Data (Omega Logistics)

Projet d'étude **Simplon — Data Engineer** (Blocs 1, 2 et 3) mettant en œuvre une plateforme data complète, conteneurisée, orchestrée, testée et conforme RGPD / RGESN / RGAA pour un prestataire logistique 3PL fictif (**Omega Logistics**).

---

## Architecture globale

```mermaid
flowchart LR
    S["5 Sources<br/>FluxPro · TransFlow API · Scraping<br/>CSV Clients · Historique 25k"] -->|Python Extract| B["SeaweedFS S3<br/>Bronze (Raw · 30j)"]
    B -->|DuckDB SQL + SHA-256| SV["SeaweedFS S3<br/>Silver (Parquet)"]
    SV -->|DuckDB -> PG| STG[("PostgreSQL<br/>staging_db (MERISE)")]
    STG -->|SQLModel| API["Omega Data API<br/>FastAPI · JWT + RBAC :8000"]
    STG -->|postgres_fdw + SCD2| DWH[("PostgreSQL<br/>omega_bi (Kimball)")]
    DWH --> MB["Metabase BI :3000<br/>dm_commercial · dm_exploitation"]
    AF["Apache Airflow 2.10<br/>datacore_pipeline (@daily)"] -.-> B & SV & STG & DWH
```

### Stack technique
- **Langage & tooling** : Python 3.12 · `uv` · `ruff` · `pytest` (76 tests) · GitHub Actions CI
- **Data Lake & ETL** : SeaweedFS (S3) · DuckDB + Apache Parquet · `psycopg` v3 · `BeautifulSoup4`
- **Bases de données** : PostgreSQL 16 (`fluxpro_source`, `staging_db`, `omega_bi` via `postgres_fdw`)
- **Exposition & BI** : FastAPI + SQLModel + PyJWT (RBAC 3 rôles) · Metabase
- **Orchestration & Infra** : Apache Airflow 2.10 (`LocalExecutor`) · Docker Compose

---

## Démarrage rapide

### Prérequis
- Docker Desktop / Docker Engine (Compose v2)
- Python 3.12 + [`uv`](https://docs.astral.sh/uv/) (pour les commandes locales et les tests)

### 1. Préparer la configuration et lancer la stack
```powershell
# Copier les templates de configuration
cp .env.example .env
cp seaweedfs/s3.example.json seaweedfs/s3.json

# Installer l'environnement Python local (optionnel pour CLI & tests)
uv sync --dev

# Builder et démarrer tous les services Docker
docker compose up -d --build

# Vérifier que tous les conteneurs tournent
docker compose ps
```

### 2. Services et interfaces disponibles
| Service | URL | Identifiants par défaut (`.env.example`) |
|---|---|---|
| **Omega Data API (Swagger)** | `http://localhost:8000/docs` | `admin@omega.com` / `admin_pass` *(+ `bi@omega.com`, `analyste@omega.com`)* |
| **Apache Airflow** | `http://localhost:8080` | `admin` / `admin` |
| **Metabase BI** | `http://localhost:3000` | Compte créé au 1er lancement (connexion DB : `postgres:5432` / `omega_bi`) |
| **Adminer (dev)** | `http://localhost:8081` | Serveur `postgres` · `admin` / `password123` |
| **SeaweedFS Filer (S3)** | `http://localhost:8888` | Buckets `bronze` et `silver` |
| **Mock TransFlow API (dev)** | `http://localhost:5050/api/health` | Header `X-API-Key: datacore-training-2026` |

---

## Exécution du pipeline ETL

### Option 1 — Via Apache Airflow (recommandé)
1. Ouvrir `http://localhost:8080`.
2. Activer le DAG **`datacore_pipeline`** (toggle **ON**) et cliquer sur **▶ Trigger DAG**.
3. Les 11 tâches s'exécutent automatiquement : **Bronze (×5)** → **Silver (×4)** → **`loading_staging`** → **`init_dwh`**.

### Option 2 — En ligne de commande locale (`uv`)
```powershell
# 1. Ingestion Bronze (5 sources -> s3://bronze/)
uv run python -m src.ingestion.extract_fluxpro
uv run python -m src.ingestion.extract_transflow
uv run python -m src.ingestion.scrap_transflow
uv run python -m src.ingestion.extract_clients
uv run python -m src.ingestion.extract_historique

# 2. Transformations Silver (s3://bronze/ -> s3://silver/*.parquet)
uv run python -m src.transformation.transform_fluxpro
uv run python -m src.transformation.transform_transflow
uv run python -m src.transformation.transform_clients
uv run python -m src.transformation.transform_historique

# 3. Chargement Staging (s3://silver/ -> staging_db)
uv run python -m src.loading.loading_staging

# 4. Chargement Entrepôt OMEGA BI (staging_db -> omega_bi via postgres_fdw + SCD2)
uv run python -m src.loading.loading_dwh
```

### Lancer Omega Data API en local (hors Docker)
```powershell
uv run uvicorn src.api.main:app --reload --port 8000
```

---

## Exploitation : Backups, Restauration & Démo SCD Type 2

### Sauvegarde complète & partielle de `omega_bi` (C16)
```powershell
# Génère un dump complet (*_omegabi_FULL.dump) et partiel schéma dwh (*_omegabi_DWH.dump) dans backups/
uv run python -m scripts.backup_dwh
```

### Restauration du dernier backup complet (C16)
```powershell
uv run python -c "from scripts.backup_dwh import restore_db; restore_db()"
```

### Démonstration de variation SCD Type 2 sur `dwh.dim_client` (C17)
```powershell
uv run python -m scripts.scd2_demo
```

---

## Qualité de code & Tests (CI/CD)

```powershell
# Vérification lint (Ruff)
uv run ruff check src dags api scripts tests

# Lancer toute la suite de tests (76 tests isolés)
uv run pytest -v

# Valider les fichiers Docker Compose
docker compose -f docker-compose.yml config --quiet
docker compose config --quiet
```

---

## Arborescence & Documentation

```text
data_core/
├── dags/                 # DAG Airflow (datacore_pipeline.py)
├── docs/                 # Livrables documentaires Bloc 1, RGPD, RGESN, RGAA, procédures DWH
├── fixtures/             # Jeu de données pédagogique & mock Flask TransFlow
├── scripts/              # Scripts d'exploitation (backup_dwh.py, scd2_demo.py)
├── sql/                  # DDL init, requêtes C9, schémas staging_db & omega_bi
├── src/
│   ├── api/              # Omega Data API (FastAPI, SQLModel, JWT + RBAC, Dockerfile)
│   ├── ingestion/        # Extractions C8 (5 sources -> Bronze S3)
│   ├── loading/          # Chargements Staging & OMEGA BI (SCD2 + quality checks)
│   ├── transformation/   # Nettoyage Silver DuckDB + Parquet (C10 + RGPD)
│   └── utils/            # Clients S3, PostgreSQL, DuckDB, logging
├── tests/                # 76 tests automatisés (pytest)
├── Dockerfile.airflow    # Image Airflow + dépendances + extensions DuckDB pré-installées
└── docker-compose.yml    # Orchestration complète de la stack
```

👉 **Index complet des livrables par compétence (C1 → C21)** : [docs/README.md](docs/README.md)
