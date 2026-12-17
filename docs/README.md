# Documentation du Programme DATA CORE — Omega Logistics

Index de correspondance entre les compétences du référentiel **Data Engineer** et les livrables produits dans ce dépôt.

---

## Bloc 1 — Cadrage, Architecture & Pilotage (C1 → C7)

| Compétence | Livrable documentaire |
|---|---|
| **C1** — Analyser l'expression d'un besoin | [01_cadrage_faisabilite.md](01_cadrage_faisabilite.md) *(Grilles d'entretien, synthèse, opportunité/faisabilité, RICE, SMART)* |
| **C2** — Cartographier les données | [02_topographie_donnees.md](02_topographie_donnees.md) *(Glossaire métier, inventaire 5 sources, MCD/MLD Staging, Étoile Kimball)* |
| **C3** — Cadre technique, RGPD, RGESN, RGAA | [03_architecture_gouvernance.md](03_architecture_gouvernance.md) *(AS IS / TO BE, matrice des flux, registre RGPD, RGESN/ACV, RGAA)* |
| **C4** — Veille technique & réglementaire | [04_veille_technique_reglementaire.md](04_veille_technique_reglementaire.md) *(DataOps/Airflow/DuckDB + RGPD/CNIL/RGAA/RGESN)* |
| **C5** — Planifier la réalisation | [05_planification_pilotage_communication.md](05_planification_pilotage_communication.md) *(Roadmap 4 phases, PERT, RACI, Budget 180 k€)* |
| **C6** — Superviser la réalisation | [05_planification_pilotage_communication.md](05_planification_pilotage_communication.md) *(Scrum Board, CoSu, suivi budgétaire, encadrement SupervIT, risques)* |
| **C7** — Communiquer | [05_planification_pilotage_communication.md](05_planification_pilotage_communication.md) *(Plan de communication & trame Kick-off E3)* |

---

## Bloc 2 — Collecte, Stockage & Exposition API (C8 → C12)

| Compétence | Implémentation dans le dépôt |
|---|---|
| **C8** — Extraction automatisée (5 sources → Bronze S3) | `src/ingestion/extract_fluxpro.py`, `extract_transflow.py`, `scrap_transflow.py`, `extract_clients.py`, `extract_historique.py` |
| **C9** — Requêtes SQL d'extraction documentées | `sql/queries/flxupro_extraction.sql`, `sql/queries/historique_analytics.sql` |
| **C10** — Nettoyage & agrégation Silver (DuckDB / Parquet) | `src/transformation/transform_fluxpro.py`, `transform_transflow.py`, `transform_clients.py`, `transform_historique.py` |
| **C11** — Base de staging MERISE & RGPD | `sql/staging/schema_staging.sql`, `src/loading/loading_staging.py`, [03_architecture_gouvernance.md](03_architecture_gouvernance.md) |
| **C12** — API REST « Omega Data API » (OpenAPI + JWT/RBAC) | `src/api/` (`main.py`, `security.py`, `schemas/`, `crud/`, `routers/`, `Dockerfile`), `tests/test_api.py` |

---

## Bloc 3 — Entrepôt de données OMEGA BI & Orchestration (C13 → C17)

| Compétence | Implémentation & Documentation |
|---|---|
| **C13** — Modélisation en étoile Kimball | `sql/dwh/schema_dwh.sql`, [02_topographie_donnees.md](02_topographie_donnees.md) |
| **C14** — Entrepôt `omega_bi`, Datamarts & Accès | `sql/dwh/schema_dwh.sql` (`dm_commercial`, `dm_exploitation`, rôles), [06_exploitation_dwh_procedures.md](06_exploitation_dwh_procedures.md) |
| **C15** — ETL `staging_db → omega_bi` & qualité | `src/loading/loading_dwh.py` (`postgres_fdw`, `run_quality_checks`), `dags/datacore_pipeline.py` (Airflow) |
| **C16** — Gestion, Backups, SLA & Metabase | `scripts/backup_dwh.py`, `dwh.etl_logs`, `dm_exploitation.v_etl_sla`, [06_exploitation_dwh_procedures.md](06_exploitation_dwh_procedures.md) |
| **C17** — Variation de dimension SCD Type 2 | `load_dim_client()` dans `src/loading/loading_dwh.py`, `scripts/scd2_demo.py`, `tests/test_dwh.py`, [06_exploitation_dwh_procedures.md](06_exploitation_dwh_procedures.md) |

---

## Bloc 4 — Perspective V2 : Data Lake OMEGA LAKE (C18 → C21)

Hors périmètre de la V1 livrée pour cette soutenance ; l'architecture cible (SeaweedFS S3 + zones `raw/staging/curated`) et la veille CNIL géolocalisation anticipent l'intégration des flux IoT temps réel (`/api/stream/capteurs`), d'un catalogue de données (OpenMetadata / DataHub) et d'une gouvernance multi-clients (RLS) en Phase 4.
