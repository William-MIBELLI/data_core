# C1 — Cadrage, Recueil du Besoin & Étude de Faisabilité

> **Programme** : DATA CORE — Refonte de l'infrastructure de données d'Omega Logistics
> **Commanditaire** : Direction des Opérations (Éléonore RAKOTO) & Pôle Data (Karim BELAÏD)
> **Périmètre** : 3 entrepôts (Lyon, Lille, Marseille) · 3 clients majeurs (NordDrive, FreshMarket, MedioTex)

---

## 1. Grilles d'entretien & Synthèse des échanges

Des entretiens semi-directifs ont été conduits (simulés selon les personas du cahier des charges) auprès des quatre profils clés de l'organisation.

### 1.1 Grille d'entretien — Karim BELAÏD (Responsable du Pôle Data)
| Thème | Questions posées | Constats & besoins exprimés |
|---|---|---|
| **Existant technique** | Comment les flux FluxPro / TransFlow / clients sont-ils collectés aujourd'hui ? | Scripts artisanaux isolés par site, non versionnés, sans supervision ni reprise sur erreur. |
| **Qualité & standardisation** | Quels incidents revenaient le plus souvent ? | Formats de dates multiples (`DD/MM/YYYY`, `YYYY-MM-DD`), unités incohérentes (`g` vs `kg`), doublons clients, écarts API/portail transporteur. |
| **Mise à disposition** | Qui consomme les données consolidées ? | Équipes BI, Data Science et Exploitation : besoin d'une base de staging propre + API REST sécurisée (OpenAPI, droits par groupes). |
| **Gouvernance** | Quelles contraintes réglementaires s'appliquent ? | Conformité RGPD stricte (pseudonymisation chauffeurs/contacts), éco-conception (RGESN), code versionné et testé (CI/CD). |

### 1.2 Grille d'entretien — Éléonore RAKOTO (Directrice des Opérations, Sponsor)
| Thème | Questions posées | Constats & besoins exprimés |
|---|---|---|
| **Pilotage** | Quels indicateurs manquent aujourd'hui en comité de direction ? | Vision consolidée du **taux de service** (% livré à l'heure), des **délais moyens**, des **coûts de transport** et des **niveaux de stock** par client, site et période. |
| **Historique** | Sur quelle profondeur temporelle analyser l'activité ? | Exploitation de l'historique 2022–2026 (25 000 expéditions) + suivi des évolutions clients dans le temps (SCD Type 2). |
| **Enjeux business** | Quel est le budget et l'horizon visé ? | Enveloppe indicative de **180 000 €** structurée en 4 phases ; premiers gains visibles dès la mise en place de la collecte et de l'entrepôt OMEGA BI. |

### 1.3 Grille d'entretien — Responsables d'entrepôt (Lyon, Lille, Marseille)
| Thème | Questions posées | Constats & besoins exprimés |
|---|---|---|
| **Opérations** | Comment suivez-vous les stocks et expéditions au quotidien ? | Extractions manuelles depuis FluxPro, manque de visibilité temps réel sur les retards transporteurs et la saturation palettes. |
| **Contraintes métier** | Quelles spécificités clients exigent une vigilance particulière ? | FreshMarket (chaîne du froid obligatoire), NordDrive (flux tendus), MedioTex (pics saisonniers). |
| **Ergonomie** | Quels outils souhaitez-vous utiliser ? | Tableaux de bord simples, filtrables par site et lisibles (accessibilité RGAA, contrastes clairs), sans avoir à écrire de SQL. |

### 1.4 Grille d'entretien — Léa FONTAINE (Data Analyst) & Thomas NGUYEN (DevOps)
| Interlocuteur | Besoins prioritaires |
|---|---|
| **Léa FONTAINE** | Disposer de datamarts prêts à l'emploi (`dm_commercial`, `dm_exploitation`) connectés à Metabase, sans avoir à joindre 12 tables normalisées. |
| **Thomas NGUYEN** | Infrastructure reproductible via Docker Compose, séparation des secrets (`.env`), CI automatisée (lint + tests), backups PostgreSQL automatisés et testés. |

---

## 2. Note de synthèse du besoin

### 2.1 Contexte et problématique
Omega Logistics (prestataire 3PL) exploite un WMS (**FluxPro**), un TMS (**TransFlow**), un portail transporteur externe et des flux CSV transmis par ses 3 clients. L'absence de pipeline centralisé entraîne des données silotées, des anomalies non détectées, une impossibilité de consolider la performance multi-sites et une exposition réglementaire (données personnelles non pseudonymisées).

### 2.2 Périmètre fonctionnel
| Dans le périmètre (V1 — Blocs 1 à 3) | Hors périmètre V1 (V2 — Bloc 4, perspective) |
|---|---|
| Cadrage, gouvernance, planification & communication (C1–C7) | Ingestion streaming temps réel SSE `/api/stream/capteurs` (IoT) |
| Collecte automatisée des 5 sources vers Data Lake S3 Bronze/Silver (C8–C10) | Déploiement catalogue de données dédié (ex. OpenMetadata / DataHub) |
| Base de staging MERISE PostgreSQL + registre RGPD (C11) | Ouverture portail self-service aux référents clients externes (RLS) |
| API REST « Omega Data API » documentée OpenAPI avec JWT + RBAC (C12) | Traitement vidéo comptage caméra & géolocalisation flotte haute fréquence |
| Entrepôt OMEGA BI (étoile Kimball, 2 datamarts, SCD Type 2, backups, Metabase) (C13–C17) | — |
| Orchestration bout en bout via Apache Airflow + CI GitHub Actions | — |

---

## 3. Étude d'opportunité & Étude de faisabilité

### 3.1 Étude d'opportunité
- **Gains opérationnels** : réduction estimée de 70 % du temps passé en consolidations manuelles CSV/Excel ; détection rapide des retards par entrepôt et transporteur.
- **Gains qualité & conformité** : suppression des doublons, standardisation des schémas, conformité RGPD par conception (*Privacy by Design* dès la couche Silver).
- **Gains stratégiques** : pilotage factuel des SLA clients (NordDrive, FreshMarket, MedioTex) et socle évolutif prêt pour la montée en charge IoT (Bloc 4).

### 3.2 Étude de faisabilité
| Axe | Évaluation | Justification & mesures d'atténuation |
|---|---|---|
| **Technique** | **Forte** | Stack 100 % open-source, éprouvée et conteneurisée (Python 3.12, DuckDB, Parquet, SeaweedFS S3, PostgreSQL 16, FastAPI, Airflow, Metabase). Volumétrie actuelle (~25k–100k lignes) parfaitement absorbée sur infrastructure sobre. |
| **Organisationnelle** | **Bonne** | Équipe interne dédiée (Pôle Data + DevOps) renforcée par le prestataire externe SupervIT. Conduite du changement prévue via rituels et formation Metabase. |
| **Financière** | **Maîtrisée** | Budget de 180 000 € cohérent avec une stack open-source (0 € de licences propriétaires), concentrant l'investissement sur l'ingénierie et l'accompagnement. |
| **Juridique (RGPD)** | **Conforme** | Pseudonymisation SHA-256 des chauffeurs/contacts, troncature des adresses à la ville, accès par groupes/rôles, registre des traitements et durée de rétention S3 (30 jours). |
| **Calendrier** | **Réaliste** | Découpage incrémental en 4 phases livrant de la valeur mesurable à chaque jalon (architecture Medallion + DWH bottom-up). |

---

## 4. Priorisation — Analyse RICE

Formule : $\text{Score RICE} = \frac{\text{Reach} \times \text{Impact} \times \text{Confidence}}{\text{Effort}}$
*(Reach : nb d'utilisateurs/processus touchés par trimestre ; Impact : 0.25 à 3 ; Confidence : % ; Effort : semaines-homme)*

| Chantier / Fonctionnalité | Reach | Impact | Confidence | Effort (s-h) | Score RICE | Priorité |
|---|---:|---:|---:|---:|---:|---|
| **Collecte automatisée 5 sources + nettoyage Silver (C8–C10)** | 50 | 3.0 | 95 % | 3.0 | **47.5** | **P1 — Critique** |
| **Entrepôt OMEGA BI + Datamarts + Metabase (C13–C15)** | 40 | 3.0 | 90 % | 3.0 | **36.0** | **P1 — Critique** |
| **Base de staging MERISE + RGPD (C11)** | 30 | 3.0 | 95 % | 2.5 | **34.2** | **P1 — Critique** |
| **Orchestration Airflow + Backups & SLA (C16)** | 25 | 2.5 | 90 % | 2.0 | **28.1** | **P2 — Haute** |
| **API REST « Omega Data API » JWT/RBAC (C12)** | 20 | 2.5 | 90 % | 2.0 | **22.5** | **P2 — Haute** |
| **Historisation clients SCD Type 2 (C17)** | 15 | 2.0 | 95 % | 1.5 | **19.0** | **P2 — Haute** |
| **Data Lake IoT temps réel & Catalogue (Bloc 4 — V2)** | 20 | 2.0 | 70 % | 4.0 | **7.0** | **P3 — V2** |

---

## 5. Objectifs SMART

| # | Objectif | Spécifique | Mesurable | Atteignable | Réaliste | Temporel |
|---|---|---|---|---|---|---|
| **O1** | **Fiabiliser la collecte** | Automatiser l'extraction et le nettoyage des 5 sources vers Bronze/Silver/Staging | 100 % des 5 sources ingérées automatiquement, 0 doublon actif en staging | Scripts Python + DuckDB orchestrés par Airflow | Volumétrie < 100k lignes/run | Fin Phase 2 (S6) |
| **O2** | **Exposer les données** | Déployer Omega Data API (OpenAPI) sécurisée par JWT et RBAC (3 rôles) | 12 endpoints métier documentés, 100 % protégés (`401`/`403`), > 30 tests API verts | FastAPI + SQLModel + PyJWT | Stack maîtrisée par l'équipe | Fin Phase 2 (S8) |
| **O3** | **Piloter la performance BI** | Construire OMEGA BI (étoile Kimball + 2 datamarts + Metabase) | 8 KPI opérationnels & commerciaux disponibles en < 2 s de réponse | PostgreSQL 16 + Metabase | Alimentation via `postgres_fdw` | Fin Phase 3 (S12) |
| **O4** | **Garantir la résilience (MCO)** | Mettre en place backups automatisés, logs SLA et SCD Type 2 | 100 % des runs tracés dans `dwh.etl_logs`, backup complet + partiel restaurable < 15 min | `pg_dump` / `pg_restore` + SCD2 SQL | Outils natifs PostgreSQL | Fin Phase 3 (S14) |
| **O5** | **Assurer la conformité RGPD** | Pseudonymiser les PII et encadrer les accès par groupes | 0 nom de chauffeur ou email en clair en Silver/Staging/DWH, 100 % des rôles restreints | SHA-256 + troncature ville + RBAC | Intégré nativement en Silver | Continu dès S5 |
