# C5, C6, C7 — Planification, Supervision & Communication

---

## 1. Feuille de route du programme DATA CORE (C5)

Le programme est découpé en **4 phases incrémentales** sur 24 semaines (~6 mois), avec un jalon de validation (*Go / No-Go*) en Comité de Suivi à chaque fin de phase.

| Phase | Horizon | Objectif principal | Livrables jalons | Statut (démo) |
|---|---|---|---|---|
| **Phase 1 — Cadrage & Gouvernance** | S1 – S4 | Recueillir le besoin, cartographier les données, valider l'architecture cible et lancer le programme | Note de synthèse, RICE/SMART, Topographie, Architecture AS IS/TO BE, RGPD/RGESN, Kick-off | **Livré** |
| **Phase 2 — Collecte, Staging & API** | S5 – S10 | Industrialiser la collecte des 5 sources (Bronze/Silver), créer `staging_db` et exposer Omega Data API | 5 scripts extraction, 4 transforms DuckDB/Parquet, `staging_db` (12 tables), FastAPI JWT/RBAC, CI/CD | **Livré** |
| **Phase 3 — Entrepôt OMEGA BI & Orchestration** | S11 – S18 | Déployer l'entrepôt en étoile Kimball, les datamarts, Metabase, le SCD Type 2, les backups et Airflow | `omega_bi`, `dm_commercial` / `dm_exploitation`, Metabase, `loading_dwh.py` (FDW + SCD2), `backup_dwh.py`, DAG Airflow | **Livré** |
| **Phase 4 — Data Lake OMEGA LAKE (V2)** | S19 – S24 | Absorber les flux massifs IoT (température, RFID, GPS, vidéo), streaming SSE et catalogue de données | Architecture OMEGA LAKE, consumer SSE, catalogue OpenMetadata, gouvernance clients externes (RLS) | **Planifié (V2)** |

### Diagramme de dépendances & planning (Jalons / PERT)

```mermaid
flowchart LR
    P1["Phase 1 : Cadrage<br/>S1-S4 (Jalon J1 : Kick-off)"]
    P2A["Phase 2a : Collecte Bronze/Silver<br/>S5-S7"]
    P2B["Phase 2b : Staging MERISE<br/>S7-S8"]
    P2C["Phase 2c : Omega Data API<br/>S8-S10 (Jalon J2)"]
    P3A["Phase 3a : OMEGA BI & ETL SCD2<br/>S11-S14"]
    P3B["Phase 3b : Metabase, Backups & Airflow<br/>S15-S18 (Jalon J3)"]
    P4["Phase 4 : OMEGA LAKE IoT<br/>S19-S24 (Jalon J4)"]

    P1 --> P2A --> P2B --> P2C
    P2B --> P3A --> P3B --> P4
```

*Chemin critique (PERT)* : `P1 (4s) → P2a (3s) → P2b (2s) → P3a (4s) → P3b (4s) → P4 (6s)`. L'API (`P2c`) peut avancer en parallèle dès que `staging_db` (`P2b`) est stabilisée.

---

## 2. Équipe projet & Matrice RACI (C5)

*(R = Responsable de réalisation · A = Approbateur / Décisionnaire · C = Consulté · I = Informé)*

| Activité / Livrable | Éléonore RAKOTO (Sponsor) | Karim BELAÏD (Resp. Data) | Chef de projet Data Eng. (Vous) | Sophie MARTIN (Lead DE) | Yanis DUPONT (DE) | Léa FONTAINE (DA) | Thomas NGUYEN (DevOps) | Resp. Entrepôts | SupervIT (Prestataire) |
|---|---|---|---|---|---|---|---|---|---|
| Cadrage, budget & Go/No-Go | **A** | **C** | **R** | C | I | C | C | C | I |
| Architecture cible, RGPD, CI/CD | I | **A** | **R** | **C** | C | I | **R** | I | C |
| Collecte Bronze/Silver & Staging | I | A | **R** | C | **R** | I | C | I | C |
| Omega Data API (C12) | I | A | **R** | **C** | R | C | C | I | R (appui) |
| Modélisation OMEGA BI & ETL (C13–C17) | I | A | **R** | **C** | R | **C** | C | C | I |
| Tableaux de bord Metabase | I | C | C | I | I | **R** | I | **C** | I |
| Infrastructure Docker, Backups & Sécu | I | A | C | C | I | I | **R** | I | **R** (intégration) |
| Communication & Kick-off | **A** | **C** | **R** | I | I | I | I | **I** | I |

---

## 3. Budget prévisionnel & Tableau de suivi budgétaire (C5, C6)

Enveloppe globale allouée : **180 000 €** (stack 100 % open-source → 0 € de licences propriétaires).

| Poste budgétaire | Contenu | Budget prévu | Engagé (Fin Phase 3) | Reste à engager (Phase 4) | Écart | Statut |
|---|---|---:|---:|---:|---:|---|
| **Bloc 1 — Pilotage & Gouvernance** | Cadrage, animation, communication, veille, RGPD | 25 000 € | 23 500 € | 1 500 € | -1 500 € | Maîtrisé |
| **Bloc 2 — Collecte, Staging & API** | Scripts C8–C10, `staging_db`, Omega Data API, CI/CD | 45 000 € | 44 000 € | 0 € | -1 000 € | Clôturé |
| **Bloc 3 — Entrepôt OMEGA BI** | Modélisation Kimball, ETL SCD2, Metabase, Backups, Airflow | 55 000 € | 52 500 € | 2 500 € | 0 € | Clôturé |
| **Bloc 4 — OMEGA LAKE & IoT (V2)** | Stockage massif, streaming SSE, catalogue, SupervIT | 55 000 € | 0 € | 55 000 € | 0 € | À engager |
| **Total programme DATA CORE** | | **180 000 €** | **120 000 €** | **59 000 €** | **-2 500 €** | **Vert** |

---

## 4. Organisation Agile, Rituels & Encadrement prestataire (C6)

### 4.1 Outil de pilotage (Scrum Board)
Pilotage en sprints de **2 semaines** sur un tableau Kanban/Scrum (Jira / Trello / GitHub Projects) structuré en 5 colonnes : `Backlog (priorisé RICE)` → `À faire (Sprint)` → `En cours` → `Revue / Tests CI` → `Terminé (Mergé sur main)`.
Chaque ticket est lié à une branche Git dédiée (`feat/ingest`, `feat/silver`, `feat/staging`, `feat/api`, `feat/dwh`, `feat/airflow`) et ne passe en `Terminé` qu'après **PR validée + CI verte** (Ruff + 76 tests Pytest + validation Docker Compose).

### 4.2 Rituels d'équipe documentés
| Rituel | Fréquence | Durée | Participants | Objectif & livrable |
|---|---|---|---|---|
| **Daily / Point synchro** | 2–3× / semaine | 15 min | Équipe Data + DevOps | Lever les blocages techniques immédiats |
| **Point hebdomadaire technique** | Hebdomadaire (mardi) | 45 min | Chef de projet, Sophie, Yanis, Léa, Thomas, SupervIT | Revue d'avancement sprint, revue PR, qualité données, suivi risques |
| **Revue de sprint & Démo** | Toutes les 2 semaines | 1h | Équipe + Karim + référents métier | Démonstration fonctionnelle (Swagger, Airflow, Metabase) |
| **Comité de Suivi (« CoSu »)** | Mensuel | 1h | Éléonore RAKOTO, Karim BELAÏD, Chef de projet | Météo projet, avancement jalons, suivi budgétaire, arbitrages Go/No-Go |

### 4.3 Encadrement du prestataire externe « SupervIT »
- **Périmètre confié** : appui à l'intégration infrastructure/sécurité, montée en charge Phase 4 (IoT / catalogue) et tests de charge.
- **Contrôle & qualité** :
  - Convention de développement obligatoire (Git Flow, PR revues par Sophie MARTIN, passage obligatoire CI Ruff + Pytest).
  - Clauses **SLA** (temps de réponse incident critique < 4h, documentation systématique livrée en Markdown).
  - Clauses **RGPD** (sous-traitant au sens de l'art. 28 RGPD : pas de données réelles hors environnement sécurisé) et **RGESN** (optimisation ressources conteneurs).
  - Suivi hebdomadaire des jours consommés vs forfait dans le tableau budgétaire.

### 4.4 Registre des principaux risques
| Risque | Probabilité | Impact | Mesure d'atténuation |
|---|---|---|---|
| Évolution non annoncée du format CSV d'un client | Élevée | Moyen | Parsing multi-formats (`try_strptime`), contrôles qualité automatiques, retries Airflow + alertes logs |
| Indisponibilité portail transporteur (scraping) | Moyenne | Moyen | Dépendance fine par source + priorité API TransFlow (`QUALIFY ROW_NUMBER()`) |
| Fuite de données personnelles (chauffeurs / contacts) | Faible | Critique | Pseudonymisation SHA-256 dès Silver, RBAC API strict (`403` BI sur transport), purge Bronze 30j |
| Perte ou corruption de l'entrepôt `omega_bi` | Faible | Critique | Backups `pg_dump` complet + partiel (`scripts/backup_dwh.py`) + tests de restauration `pg_restore` |

---

## 5. Plan de communication & Réunion de lancement — Kick-off (C7 / Épreuve E3)

### 5.1 Matrice de communication
| Cible | Message clé | Canal | Fréquence | Responsable |
|---|---|---|---|---|
| **Direction (Éléonore RAKOTO)** | Avancement jalons, ROI, budget, arbitrages | Présentation CoSu (slides accessibles RGAA) + compte rendu mail | Mensuelle | Chef de projet |
| **Pôle Data (Karim & équipe)** | Priorités sprint, veille technique, état CI/pipelines | Slack `#data-core`, Scrum Board, GitHub PR | Continue / Hebdo | Chef de projet & Lead DE |
| **Responsables d'entrepôt (Lyon, Lille, Marseille)** | Accès Metabase, nouveautés KPI, guide d'utilisation | Atelier démo + fiche utilisateur accessible | À chaque jalon majeur | Chef de projet & Léa |
| **Référents clients (NordDrive, FreshMarket, MedioTex)** | Fiabilisation des échanges CSV, qualité de service | Note d'information transmise via Karim / Direction | Trimestrielle | Karim BELAÏD |
| **Prestataire SupervIT** | Spécifications techniques, livrables attendus, SLA | Point hebdo + tickets Jira/GitHub | Hebdomadaire | Chef de projet & Thomas |

### 5.2 Trame d'animation de la réunion de lancement (Kick-off — 30 min)
1. **Ouverture & Enjeux (5 min)** : rappel des constats terrain (silos FluxPro/TransFlow/clients) et des objectifs SMART du programme DATA CORE.
2. **Périmètre & Architecture cible (8 min)** : présentation visuelle `AS IS → TO BE` (Medallion + Staging + API + OMEGA BI), garanties RGPD & éco-conception.
3. **Feuille de route, Budget & Rôles (8 min)** : présentation des 4 phases, des jalons, du budget 180 000 € et du RACI (dont le rôle de SupervIT).
4. **Mode de fonctionnement & Communication (5 min)** : rituels (point hebdo, CoSu mensuel), canaux et prochaines actions immédiates (Sprint 1).
5. **Questions / Réponses & Validation du lancement (4 min)** : recueil des attentes des responsables d'entrepôt et validation formelle du Go Phase 2 par Éléonore RAKOTO.
