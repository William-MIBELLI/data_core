# C3 — Cadre Technique, Architecture, RGPD, RGESN & RGAA

---

## 1. Étude d'architecture : Existant (`AS IS`) vs Cible (`TO BE`)

### 1.1 Architecture existante (`AS IS`)
Avant le programme DATA CORE, chaque site exploitait des extractions manuelles et scripts locaux sans industrialisation :

```mermaid
flowchart LR
    FP[(WMS FluxPro)] -->|Exports CSV manuels| XLS1[Fichiers locaux Lyon]
    TF[API TransFlow] -->|Appels ad-hoc| XLS2[Scripts non versionnés]
    CL[CSV NordDrive / FreshMarket / MedioTex] -->|Emails / dossiers partagés| XLS3[Retraitements Excel manuels]
    HIST[Historique 25k lignes] -->|Inexploité| DIR[Direction sans KPI consolidés]
    XLS1 --> DIR
    XLS2 --> DIR
    XLS3 --> DIR
```

**Limites critiques** : silos par site, erreurs manuelles, données personnelles en clair, absence d'API, pas d'historisation ni de supervision.

### 1.2 Architecture cible (`TO BE` — Implémentée)

```mermaid
flowchart LR
    subgraph Sources ["1. Sources (C8)"]
        FP[(FluxPro DB)]
        TF[TransFlow REST API]
        SC[Portail HTML]
        CL[CSV Clients x3]
        HI[Historique 25k]
    end

    subgraph Lake ["2. Data Lake S3 (SeaweedFS)"]
        BR["Bronze (Raw)<br/>CSV/JSON + Hive date<br/>Rétention 30j"]
        SV["Silver (Cleaned)<br/>Parquet colonnaire<br/>RGPD SHA-256"]
    end

    subgraph Serving ["3. Stockage & Exposition"]
        STG[(PostgreSQL<br/>staging_db<br/>12 tables MERISE)]
        API["Omega Data API<br/>FastAPI + JWT/RBAC<br/>OpenAPI :8000"]
        DWH[(PostgreSQL<br/>omega_bi<br/>Étoile Kimball + SCD2)]
        MB["Metabase BI :3000<br/>dm_commercial<br/>dm_exploitation"]
    end

    FP & TF & SC & CL & HI -->|Python Extract| BR
    BR -->|DuckDB SQL| SV
    SV -->|DuckDB -> PG| STG
    STG -->|SQLModel| API
    STG -->|postgres_fdw + SCD2| DWH
    DWH --> MB

    AF["Apache Airflow 2.10<br/>datacore_pipeline (@daily)"] -.->|Orchestre| BR & SV & STG & DWH
```

### 1.3 Justification des choix techniques

| Brique | Choix retenu | Alternatives écartées | Justification (coût, perf, éco-conception) |
|---|---|---|---|
| **Stockage objet** | **SeaweedFS (S3)** | AWS S3, MinIO | Open-source, léger en RAM, API S3 standard compatible `boto3` et DuckDB `httpfs`, souverain/local. |
| **Moteur ETL fichiers** | **DuckDB + Parquet** | Apache Spark, Pandas | Traitement SQL vectorisé colonnaire in-process ; 10x plus sobre en RAM/CPU qu'un cluster Spark pour cette volumétrie (RGESN). |
| **Staging & DWH** | **PostgreSQL 16** (`staging_db`, `omega_bi`) | ClickHouse, Snowflake | Multi-utilisateurs natif, connecteur Metabase natif, rôles/droits `GRANT` par datamart (C14), `postgres_fdw`, `pg_dump`/`pg_restore` (C16). Migration vers ClickHouse/BigQuery aisée si volumétrie > 10M lignes. |
| **API REST** | **FastAPI + SQLModel + PyJWT** | Flask, Django REST | Documentation OpenAPI/Swagger auto-générée (C12), typage strict Pydantic v2, RBAC déclaratif par router. |
| **Orchestration** | **Apache Airflow 2.10** (`LocalExecutor`) | Cron, Prefect | Standard marché DataOps, graphe de dépendances fin (`TaskGroup`), retries automatiques, logs centralisés, UI de supervision. |
| **BI** | **Metabase** | Power BI, Superset | Open-source, conteneurisé, branché directement sur `dm_commercial` / `dm_exploitation` et `v_etl_sla`. |

---

## 2. Matrice des flux

| Flux | Source | Destination | Protocole / Outil | Format | Fréquence | Sécurité |
|---|---|---|---|---|---|---|
| F1 | `fluxpro_source` | `s3://bronze/fluxpro/` | `psycopg` `COPY TO` + `boto3` | CSV | Quotidienne | Identifiants `.env` + réseau `datacore_net` |
| F2 | `transflow-api` | `s3://bronze/transflow/` | HTTP REST (`requests`) | JSON | Quotidienne | Header `X-API-Key` |
| F3 | Portail transporteur | `s3://bronze/scraping/` | HTTP HTML (`BeautifulSoup4`) | JSON | Quotidienne | Rate limiting / User-Agent propre |
| F4 | Fichiers clients & Historique | `s3://bronze/` | Filesystem + `boto3` | CSV | Quotidienne | Montage volume `:ro` dans Airflow |
| F5 | `s3://bronze/` | `s3://silver/` | DuckDB `httpfs` | Parquet | Quotidienne | Pseudonymisation SHA-256 + dédoublonnage |
| F6 | `s3://silver/` | `staging_db` | DuckDB `postgres` ext. | SQL | Quotidienne | `TRUNCATE` transactionnel + FK |
| F7 | `staging_db` | `omega_bi` (`dwh`) | `postgres_fdw` + `psycopg` | SQL | Quotidienne | SCD Type 2 + quality checks + `etl_logs` |
| F8 | `staging_db` | Consommateurs BI / DS | HTTP REST (FastAPI) | JSON | À la demande | **JWT (`HS256`, 30 min) + RBAC 3 rôles** |
| F9 | `omega_bi` | Direction / Exploitation | Metabase (`dm_*`) | SQL / Web | Temps réel | Rôles Postgres `role_commercial` / `role_exploitation` |

---

## 3. Mise en conformité RGPD & Registre des traitements (C3, C11, C16)

### 3.1 Registre simplifié des traitements

| Traitement | Finalité | Base légale | Données personnelles concernées | Mesures de protection (Privacy by Design) | Durée de conservation | Destinataires |
|---|---|---|---|---|---|---|
| **Collecte Bronze (S3)** | Archivage brut temporaire pour audit / reprise | Intérêt légitime (exécution contrat 3PL) | Nom chauffeur, contact transporteur, adresse livraison | Accès restreint aux Data Engineers uniquement | **30 jours** (politique de rétention automatique S3 `Lifecycle`) | Équipe Data Engineering |
| **Transformation Silver & Staging** | Consolidation opérationnelle & exposition API | Exécution contractuelle | Aucune PII en clair : `chauffeur_hash`, `contact_hash`, `ville_livraison` | **Pseudonymisation SHA-256** irréversible dès Silver ; **minimisation** (suppression numéro/rue, conservation ville uniquement) | Durée contractuelle active (purge annuelle) | API REST (accès `tournees`/`livraisons`/`transporteurs` limité à `ADMIN` & `ANALYSTE`) |
| **Entrepôt OMEGA BI** | Pilotage analytique & KPI logistiques | Intérêt légitime (pilotage activité) | Aucune donnée nominative de chauffeur ; `contact_hash` dans `dim_transporteur` (non exposé dans les datamarts `dm_*`) | Séparation par datamarts (`dm_commercial`, `dm_exploitation`), droits par groupes | **5 ans** (données statistiques agrégées) | Direction, Commerciaux, Exploitation via Metabase |

### 3.2 Procédure de tri et de suppression des données personnelles
1. **Rétention automatisée Bronze** : à la création du bucket `bronze`, `S3Client.ensure_bucket_exist(..., retention_day=30)` applique une règle de cycle de vie purgeant tout objet brut > 30 jours.
2. **Tri dès la couche Silver** : `transform_transflow.py` remplace systématiquement `chauffeur` et `contact` par leur empreinte `SHA-256` et ne conserve que la commune (`ville_livraison`), éliminant les adresses exactes avant tout chargement en base relationnelle.
3. **Minimisation des accès API & DWH** : gestion exclusivement **par groupes/rôles** (jamais par individu) :
   - **Omega Data API** : `ADMIN` (tout), `BI` (données analytiques/commerciales — `403` sur `/tournees`, `/livraisons`, `/transporteurs`), `ANALYSTE` (référentiels + suivi transport — `403` sur `/historique_expedition`, `/commandes_clients`).
   - **OMEGA BI** : `role_commercial` (`dm_commercial` uniquement), `role_exploitation` (`dm_exploitation` uniquement).

---

## 4. Stratégie d'éco-responsabilité (RGESN) & ACV simplifiée

### 4.1 Application du référentiel RGESN
- **Sobriété de l'architecture** : choix de **DuckDB in-process** au lieu d'un cluster distribué Spark/Hadoop (évite plusieurs Go de RAM et nœuds allumés en permanence pour ~25k–100k lignes).
- **Compression & format colonnaire** : stockage Silver en **Apache Parquet** (réduction de ~70–80 % du volume disque et bande passante S3 par rapport au CSV/JSON) + partitionnement par `annee` sur l'historique (*partition pruning*).
- **Conteneurs légers** : utilisation d'images `postgres:16-alpine` et `python:3.12-slim`, installation `--no-cache-dir`, séparation `--no-dev` dans le Dockerfile API.
- **Cycle de vie des données** : purge automatique Bronze à 30 jours, rotation planifiée des dumps PostgreSQL (`backups/`).
- **Critères éco-responsables pour le prestataire SupervIT** : inclusion dans le cahier des charges prestataire de clauses sur l'hébergement bas-carbone, l'optimisation des requêtes SQL (indexation systématique) et la limitation des traitements redondants.

### 4.2 Analyse du Cycle de Vie (ACV) simplifiée des livrables numériques
| Phase du cycle de vie | Principal impact environnemental | Mesure de réduction mise en place |
|---|---|---|
| **Conception & Dev** | Postes de travail, runs CI/CD répétés | Cache `uv` activé en CI GitHub Actions, tests API isolés sur SQLite en mémoire (3 secondes d'exécution). |
| **Exécution (Run)** | CPU/RAM des pipelines quotidiens & stockage | Exécution batch nocturne (`@daily`, pas de polling inutile), DuckDB vectorisé, Parquet compressé, `noload` / `joinedload` sur l'API pour éviter le problème N+1 SQL. |
| **Fin de vie / Archivage** | Accumulation de données froides inutiles | Politique de rétention Bronze 30 jours, nettoyage des backups anciens, documentation sobre en Markdown/Slidev. |

---

## 5. Stratégie d'accessibilité numérique (RGAA)

Appliquée à l'ensemble des livrables documentaires, présentations Slidev, API et tableaux de bord Metabase (référentiel RGAA 4.1.2, recommandations association Valentin Haüy & Microsoft) :
- **Contrastes & couleurs** : ratio de contraste texte/fond ≥ 4.5:1 ; aucune information véhiculée uniquement par la couleur (doublage par labels texte, icônes ou motifs dans les graphiques Metabase et statuts).
- **Structuration sémantique** : hiérarchie stricte de titres (`H1` → `H2` → `H3`), tableaux avec en-têtes explicites, textes alternatifs sur chaque schéma/capture, liens descriptifs.
- **Lisibilité** : polices sans-serif lisibles (≥ 14–16 pt en présentation), phrases courtes, glossaire des acronymes (3PL, WMS, TMS, SCD2, SLA).
- **Adaptation des postes de travail** : anticipation dès l'avant-projet de la compatibilité lecteur d'écran / navigation clavier sur Metabase et Swagger UI, possibilité de bascule thème clair/sombre et zoom navigateur jusqu'à 200 % sans perte d'information.
