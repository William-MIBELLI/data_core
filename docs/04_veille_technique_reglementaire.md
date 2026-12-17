# C4 — Veille Technique et Réglementaire

---

## 1. Dispositif de veille mis en place

| Dimension | Modalité retenue |
|---|---|
| **Périmètre** | 1) Orchestration ETL & pratiques **DataOps** (Airflow, DuckDB, Parquet, CI/CD Data) · 2) Réglementation **RGPD / CNIL**, **RGAA** et **RGESN**. |
| **Sources suivies** | Documentation officielle (Apache Airflow, DuckDB, FastAPI, PostgreSQL), blogs techniques (Astronomer, MotherDuck, Data Engineering Weekly), sources officielles **CNIL**, **DINUM** (`ecoresponsable.numerique.gouv.fr`, `accessibilite.numerique.gouv.fr`). |
| **Outils** | Agrégateur RSS (Feedly / Inoreader), alertes GitHub Releases sur les dépendances majeures (`pyproject.toml`), suivi vulnérabilités Dependabot. |
| **Fréquence & diffusion** | **Veille hebdomadaire** (1h le vendredi matin) → synthèse courte (5 points max) partagée sur le canal Slack `#data-core-veille` et archivée dans le dépôt Git pour Karim BELAÏD, Sophie MARTIN et l'équipe technique. |

---

## 2. Synthèse de veille — DataOps & Orchestration ETL

### 2.1 Tendances clés observées
1. **Architecture « Small-to-Medium Data » sobre (DuckDB + Parquet + S3)** :
   - La majorité des PME/ETI (dont Omega Logistics) traitent moins de quelques centaines de Go par jour. Les moteurs analytiques embarqués vectorisés (**DuckDB**, **Polars**) supplantent Spark sur ce segment en divisant les coûts d'infrastructure et la complexité opérationnelle.
   - *Application directe dans DATA CORE* : couche Silver 100 % DuckDB + Parquet sur SeaweedFS S3.
2. **Apache Airflow 2.10+ & bonnes pratiques DataOps** :
   - Généralisation des `TaskGroup`, de la TaskFlow API, des **imports paresseux (*lazy imports*)** dans les tâches pour alléger le parsing du Scheduler, et de la pré-installation des dépendances dans une image Docker dédiée (`Dockerfile.airflow`) plutôt que `_PIP_ADDITIONAL_REQUIREMENTS` au runtime.
   - *Application directe dans DATA CORE* : `Dockerfile.airflow` avec pré-installation des extensions DuckDB (`httpfs`, `postgres`) + DAG `datacore_pipeline.py` avec dépendances fines par source.
3. **Qualité de code & CI/CD Data (`uv`, `ruff`, `pytest`)** :
   - Adoption massive de la toolchain Rust Python (**`uv`** pour la résolution reproductible via `uv.lock`, **`ruff`** pour le lint ultra-rapide) et des tests automatisés isolés (SQLite en mémoire pour FastAPI, mocks pour les pipelines ETL/backups).
   - *Application directe dans DATA CORE* : GitHub Actions CI exécutant Ruff + 76 tests Pytest + validation `docker compose config` sur chaque PR.

---

## 3. Synthèse de veille — Réglementaire (RGPD, RGAA, RGESN)

### 3.1 Obligations RGPD / CNIL applicables à Omega Logistics
- **Pseudonymisation vs Anonymisation (avis CEPD / CNIL)** :
  - Un hash SHA-256 (`chauffeur_hash`, `contact_hash`) constitue une **pseudonymisation** (et non une anonymisation absolue au sens RGPD, notamment si l'espace d'entrée est faible). Il réduit fortement le risque d'identification directe tout en permettant les jointures analytiques, mais les données restent soumises au principe de minimisation et de restriction d'accès.
  - *Impact DATA CORE* : accès aux routes `/tournees`, `/livraisons`, `/transporteurs` restreint aux seuls rôles `ADMIN` et `ANALYSTE` ; `contact_hash` exclu des vues datamarts Metabase.
- **Géolocalisation des véhicules salariés (recommandations CNIL — anticipation Bloc 4)** :
  - Obligation d'information préalable des chauffeurs, impossibilité de contrôle permanent en dehors des horaires de travail, bouton de désactivation vie privée si véhicule utilisé à titre personnel, durée de conservation limitée (généralement 2 mois pour le suivi opérationnel, jusqu'à 1 an pour l'optimisation de tournées).
- **Conservation limitée** :
  - Les données brutes (Bronze) ne doivent pas être conservées indéfiniment → règle de rétention automatique **30 jours** sur le bucket `bronze`.

### 3.2 Obligations RGAA 4.1.2 & RGESN v2
- **RGAA 4.1.2** : bien que juridiquement obligatoire pour le secteur public et les entreprises > 250 M€ de CA (Directive Européenne Accessibilité 2025), son application proactive sur les supports internes et dashboards Metabase garantit l'inclusivité des équipes d'entrepôt et la qualité ergonomique des livrables.
- **RGESN v2 (DINUM)** : encourage la mesure de l'utilité de chaque fonctionnalité, le choix d'architectures sobres (sans sur-provisioning), la compression des données transférées et l'extinction des ressources inutilisées — directement traduits dans nos choix Docker/DuckDB/Parquet.
