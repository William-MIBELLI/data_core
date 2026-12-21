---
theme: default
title: DATA CORE — Omega Logistics
info: Soutenance Data Engineer · Blocs 1, 2 & 3
colorSchema: dark
mdc: true
transition: fade
drawings:
  persist: false
---

<div class="section-slide h-full flex flex-col justify-between p-2">
  <div class="flex items-center justify-between">
    <span class="badge badge-cyan">Simplon · Data Engineer</span>
    <span class="text-xs text-slate-400">Soutenance Projet · 2026</span>
  </div>
  <div class="my-auto">
    <div class="text-sm font-bold tracking-widest uppercase text-sky-400 mb-2">Programme DATA CORE</div>
    <h1 class="!text-5xl !font-black !leading-tight mb-4">
      Refonte Data<br/><span class="text-sky-400">Omega Logistics</span>
    </h1>
  </div>
  <div class="grid grid-cols-4 gap-3 pt-4 border-t border-slate-700/60 text-xs">
    <div class="card card-amber py-2"><strong class="text-amber-300">Bloc 1 · C1–C7</strong><br/>Cadrage &amp; Pilotage</div>
    <div class="card card-cyan py-2"><strong class="text-sky-300">Bloc 2 · C8–C12</strong><br/>Bronze/Silver · API</div>
    <div class="card card-emerald py-2"><strong class="text-emerald-300">Bloc 3 · C13–C17</strong><br/>OMEGA BI · SCD2 · MCO</div>
    <div class="card card-violet py-2"><strong class="text-violet-300">DataOps</strong><br/>Airflow · 76 Tests · CI</div>
  </div>
</div>

<!--
INTRO (30s) :
- Présentation du programme DATA CORE pour Omega Logistics (3PL, 3 sites : Lyon, Lille, Marseille ; 3 clients : NordDrive, FreshMarket, MedioTex).
- Survol rapide du cadrage (Bloc 1), puis gros focus technique : Medallion + API (Bloc 2), OMEGA BI + SCD2 + Backups (Bloc 3) et Airflow / CI-CD.
-->

---

# Fil rouge de la soutenance

<div class="grid grid-cols-2 gap-4 mt-4">
  <div class="card card-amber py-3">
    <div class="flex items-center justify-between mb-2">
      <span class="badge badge-amber">01 · Cadrage</span>
      <span class="text-xs font-bold text-slate-400">C1 → C7</span>
    </div>
    <ul class="text-xs text-slate-200 space-y-1 list-disc pl-4">
      <li>Existant (AS IS) &amp; Cible (TO BE)</li>
      <li>SMART &amp; RICE · Gantt &amp; PERT</li>
      <li>Budget &amp; Pilotage</li>
    </ul>
  </div>
  <div class="card card-cyan py-3">
    <div class="flex items-center justify-between mb-2">
      <span class="badge badge-cyan">02 · Collecte &amp; API</span>
      <span class="text-xs font-bold text-slate-400">C8 → C12</span>
    </div>
    <ul class="text-xs text-slate-200 space-y-1 list-disc pl-4">
      <li>Architecture TO BE &amp; Git · 5 sources → Silver S3</li>
      <li>MCD · MLD Staging (12 tables)</li>
      <li>Omega Data API (FastAPI · JWT/RBAC)</li>
    </ul>
  </div>
  <div class="card card-emerald py-3">
    <div class="flex items-center justify-between mb-2">
      <span class="badge badge-emerald">03 · OMEGA BI</span>
      <span class="text-xs font-bold text-slate-400">C13 → C17</span>
    </div>
    <ul class="text-xs text-slate-200 space-y-1 list-disc pl-4">
      <li>Étoile Kimball, Surrogate Keys &amp; SCD Type 2</li>
      <li>2 Datamarts &amp; Rôles PostgreSQL</li>
      <li>ETL FDW, Backups, SLA &amp; Metabase</li>
    </ul>
  </div>
  <div class="card card-violet py-3">
    <div class="flex items-center justify-between mb-2">
      <span class="badge badge-violet">04 · DataOps &amp; V2</span>
      <span class="text-xs font-bold text-slate-400">Prod &amp; Suite</span>
    </div>
    <ul class="text-xs text-slate-200 space-y-1 list-disc pl-4">
      <li>DAG Airflow (11 tâches) · 76 tests &amp; CI</li>
      <li>RGPD · RGESN · RGAA</li>
      <li>Perspectives V2 (OMEGA LAKE) &amp; Démo</li>
    </ul>
  </div>
</div>

<!--
Transition rapide vers le contexte métier et l'architecture globale.
-->

---

# Contexte &amp; Enjeux — Omega Logistics

<span class="badge badge-amber mb-3">C1 · Problématique métier</span>

<div class="grid grid-cols-3 gap-4 mt-2">
  <div class="card card-cyan">
    <h3 class="text-sky-300 mb-2">Activité 3PL</h3>
    <ul class="text-sm text-slate-200 space-y-1.5 list-disc pl-4">
      <li>3 sites : <strong>Lyon, Lille, Marseille</strong></li>
      <li>WMS <strong>FluxPro</strong> (stocks, commandes)</li>
      <li>TMS <strong>TransFlow</strong> (tournées, colis)</li>
    </ul>
  </div>
  <div class="card card-amber">
    <h3 class="text-amber-300 mb-2">3 Clients hétérogènes</h3>
    <ul class="text-sm text-slate-200 space-y-1.5 list-disc pl-4">
      <li><strong>NordDrive</strong> · Auto (flux tendus)</li>
      <li><strong>FreshMarket</strong> · Froid (g → kg)</li>
      <li><strong>MedioTex</strong> · Textile (saisonnier)</li>
    </ul>
  </div>
  <div class="card card-coral">
    <h3 class="text-rose-300 mb-2">Irritants AS IS</h3>
    <ul class="text-sm text-slate-200 space-y-1.5 list-disc pl-4">
      <li>Flux artisanaux silotés par site</li>
      <li>Dates, unités &amp; doublons bruts</li>
      <li>PII chauffeurs <strong>en clair</strong></li>
      <li>Aucun KPI consolidé Direction</li>
    </ul>
  </div>
</div>

<!--
Notes orales :
- Entretiens simulés avec Éléonore RAKOTO (Sponsor), Karim BELAÏD (Resp. Data), Sophie MARTIN (Lead DE), Léa FONTAINE (Data Analyst), Thomas NGUYEN (DevOps) et les 3 responsables d'entrepôt.
- Objectif : passer de silos artisanaux à une chaîne industrialisée, sécurisée et pilotable.
-->

---

# Existant (AS IS) — Architecture initiale

<span class="badge badge-coral mb-2">C1 · Silos artisanaux, doublons &amp; risques RGPD</span>

<div class="mt-2 flex justify-center">
  <img src="/assets/architecture_as_is.svg" alt="Architecture existante AS IS : silos FluxPro, TransFlow, portail web, 3 CSV clients hétérogènes, exports Excel manuels et risques RGPD" class="w-full max-h-[375px] object-contain rounded-xl border border-slate-700/60" />
</div>

<div class="text-xs text-slate-400 text-center mt-2">
  <strong class="text-sky-300">WMS</strong> : <em>Warehouse Management System</em> (gestion d'entrepôt &amp; stocks) · <strong class="text-sky-300">TMS</strong> : <em>Transport Management System</em> (tournées &amp; livraisons)
</div>

<!--
Notes orales :
- Définitions clés :
  * WMS (Warehouse Management System) : logiciel de gestion d'entrepôt (stocks, préparation de commandes, expéditions) -> FluxPro.
  * TMS (Transport Management System) : logiciel de gestion du transport (tournées, transporteurs, suivi des colis) -> TransFlow.
  * Ad-hoc : fait ponctuellement / à la demande, sans automatisation ni planification.
- État des lieux (AS IS) avant DATA CORE : silos par site, exports manuels / Excel, doublons, unités incompatibles (g vs kg), PII chauffeurs en clair -> 0 KPI consolidé et fort risque RGPD.
-->

---

# Cible (TO BE) — Vision simplifiée

<span class="badge badge-emerald mb-4">C3 · Architecture cible (détaillée au Bloc 2)</span>

<div class="grid grid-cols-9 items-center gap-2 my-14 text-center">
  <div class="card card-amber py-6 font-bold text-amber-300 text-sm">Collecte</div>
  <div class="pipe-arrow text-sky-400 text-xl">→</div>
  <div class="card card-cyan py-6 font-bold text-sky-300 text-sm">Nettoyage<br/>&amp; RGPD</div>
  <div class="pipe-arrow text-sky-400 text-xl">→</div>
  <div class="card card-violet py-6 font-bold text-violet-300 text-sm">Stockage<br/>unifié</div>
  <div class="pipe-arrow text-sky-400 text-xl">→</div>
  <div class="card card-emerald py-6 font-bold text-emerald-300 text-sm">API &amp;<br/>BI</div>
  <div class="pipe-arrow text-sky-400 text-xl">→</div>
  <div class="card py-6 font-bold text-slate-200 text-sm">Airflow<br/>&amp; CI/CD</div>
</div>

<!--
Notes orales :
- Transition rapide AS IS -> TO BE pour fermer le cadrage métier : on passe de silos Excel manuels à 4 grandes briques industrialisées.
- Annoncer : "Je vous montrerai le schéma d'architecture technique complet dès le début du Bloc 2 !"
-->

---

# Objectifs SMART

<span class="badge badge-amber mb-3">C1 · Spécifique · Mesurable · Atteignable · Réaliste · Temporellement défini</span>

| # | Objectif | Cible mesurable | Échéance |
|---|---|---|---|
| **O1** | **Collecte &amp; Silver** | **100 %** des 5 sources automatisées · **0 doublon** | S6 |
| **O2** | **Omega Data API** | **12 endpoints** OpenAPI · JWT/RBAC · **31 tests** verts | S10 |
| **O3** | **Entrepôt OMEGA BI** | **8 KPI** Direction &amp; Exploitation · réponse **&lt; 2 s** | S16 |
| **O4** | **MCO &amp; Résilience** | **100 %** logs SLA (`etl_logs`) · **RTO &lt; 15 min** | S18 |
| **O5** | **Conformité RGPD** | **0 PII en clair** dès Silver · purge Bronze **30 j** | Continu |

<!--
Notes orales :
- Rappel SMART : Spécifique (clair et précis), Mesurable (indicateur chiffré), Atteignable (réaliste avec les moyens), Réaliste/Pertinent (aligné métier), Temporellement défini (échéance fixée : S6, S10, S16, S18).
- Tous les objectifs V1 (O1 à O5) sont livrés et démontrables aujourd'hui.
- Détail des grilles d'entretien et de l'étude de faisabilité dans docs/01_cadrage_faisabilite.md.
-->

---

# Priorisation — Analyse RICE

<span class="badge badge-amber mb-2">C1 · Score = (Reach × Impact × Confidence) / Effort</span>

| Chantier | R | I | C | E | Score | Priorité |
|---|---:|---:|---:|---:|---:|---|
| **Collecte 5 sources + Silver DuckDB** | 50 | 3.0 | 95% | 3.0 | **47.5** | <span class="badge badge-emerald">P1</span> |
| **Entrepôt OMEGA BI + Metabase** | 40 | 3.0 | 90% | 3.0 | **36.0** | <span class="badge badge-emerald">P1</span> |
| **Staging MERISE + RGPD** | 30 | 3.0 | 95% | 2.5 | **34.2** | <span class="badge badge-cyan">P1</span> |
| **Airflow + Backups &amp; SLA** | 25 | 2.5 | 90% | 2.0 | **28.1** | <span class="badge badge-cyan">P2</span> |
| **Omega Data API (JWT/RBAC)** | 20 | 2.5 | 90% | 2.0 | **22.5** | <span class="badge badge-amber">P2</span> |
| **SCD Type 2 (`dim_client`)** | 15 | 2.0 | 95% | 1.5 | **19.0** | <span class="badge badge-amber">P2</span> |
| **Data Lake IoT &amp; SSE (Bloc 4)** | 20 | 2.0 | 70% | 4.0 | **7.0** | <span class="badge badge-violet">V2</span> |

<!--
Notes orales :
- La matrice RICE justifie objectivement l'ordre de développement : socle données et OMEGA BI en P1, IoT / Data Lake massif en V2 (effort élevé, confiance plus basse).
-->

---

# Feuille de route &amp; Diagramme de Gantt

<span class="badge badge-amber mb-3">C5 · 4 phases · 24 semaines</span>

<div class="card py-3">
  <div class="gantt-grid font-bold text-sky-300 border-b border-slate-700 pb-1.5 mb-2">
    <div>Phase / Lot</div>
    <div class="text-center">S1-2</div><div class="text-center">S3-4</div>
    <div class="text-center">S5-6</div><div class="text-center">S7-8</div>
    <div class="text-center">S9-10</div><div class="text-center">S11-12</div>
    <div class="text-center">S13-14</div><div class="text-center">S15-16</div>
    <div class="text-center">S17-18</div><div class="text-center">S19-20</div>
    <div class="text-center">S21-22</div><div class="text-center">S23-24</div>
  </div>
  <div class="gantt-grid mb-2">
    <div class="font-semibold text-amber-300">P1 · Cadrage &amp; Kick-off</div>
    <div class="gantt-bar bg-amber-400" style="grid-column: 2 / 4;">S1–S4 · J1</div>
  </div>
  <div class="gantt-grid mb-2">
    <div class="font-semibold text-sky-300">P2a · Collecte &amp; Silver</div>
    <div class="gantt-bar bg-sky-400" style="grid-column: 4 / 6;">S5–S7</div>
  </div>
  <div class="gantt-grid mb-2">
    <div class="font-semibold text-cyan-300">P2b · Staging MERISE</div>
    <div class="gantt-bar bg-cyan-400" style="grid-column: 5 / 6;">S7–S8</div>
  </div>
  <div class="gantt-grid mb-2">
    <div class="font-semibold text-blue-300">P2c · Omega Data API</div>
    <div class="gantt-bar bg-blue-400" style="grid-column: 5 / 7;">S8–S10 · J2</div>
  </div>
  <div class="gantt-grid mb-2">
    <div class="font-semibold text-emerald-300">P3a · OMEGA BI &amp; SCD2</div>
    <div class="gantt-bar bg-emerald-400" style="grid-column: 7 / 9;">S11–S14</div>
  </div>
  <div class="gantt-grid mb-2">
    <div class="font-semibold text-teal-300">P3b · Metabase &amp; Airflow</div>
    <div class="gantt-bar bg-teal-400" style="grid-column: 9 / 11;">S15–S18 · J3</div>
  </div>
  <div class="gantt-grid">
    <div class="font-semibold text-violet-300">P4 · OMEGA LAKE (V2)</div>
    <div class="gantt-bar bg-violet-400/80" style="grid-column: 11 / 14;">S19–S24 · J4</div>
  </div>
</div>

<!--
Notes orales :
- Utilité du diagramme de Gantt : visualiser le planning dans le temps (semaines de début et de fin de chaque lot), suivre les chevauchements entre chantiers et poser des jalons Go/No-Go pour piloter l'avancement avec le sponsor.
- 4 jalons Go/No-Go validés en CoSu : J1 Kick-off (S4), J2 Staging+API (S10), J3 OMEGA BI+Airflow (S18, livré), J4 OMEGA LAKE V2 (S24).
-->

---

# Diagramme PERT &amp; Chemin critique

<span class="badge badge-amber mb-2">C5 · Dépendances &amp; marges</span>

<div class="mt-2 flex justify-center">
  <img src="/assets/pert.svg" alt="Diagramme PERT chemin critique 18 semaines" class="w-full max-h-[290px] object-contain rounded-xl border border-slate-700/60" />
</div>

<div class="grid grid-cols-2 gap-3 mt-4 text-xs">
  <div class="card card-coral py-2"><strong class="text-rose-300">Chemin critique (marge 0) :</strong> <code>A → B → C → D → F</code> = <strong>18 sem. (V1)</strong></div>
  <div class="card card-cyan py-2"><strong class="text-sky-300">Parallélisme :</strong> <strong>API (E)</strong> développée en parallèle d'OMEGA BI (3 sem. de marge)</div>
</div>

<!--
Notes orales :
- Utilité du diagramme PERT : complémentaire du Gantt (qui montre le calendrier), le PERT modélise les dépendances logiques entre tâches, permet de calculer la durée minimale du projet via le chemin critique (marge = 0 : tout retard décale la livraison finale) et révèle les marges de manœuvre pour paralléliser les chantiers.
- Point clé : staging_db (C) est sur le chemin critique — tout retard bloque à la fois l'API et le DWH.
- Une fois staging_db figée, l'API (E) avance en parallèle du DWH (D) avec 3 semaines de marge libre.
-->

---

# Budget (180 k€) &amp; Pilotage Projet

<span class="badge badge-amber mb-3">C5 · C6 · C7</span>

<div class="grid grid-cols-2 gap-4">
  <div class="card card-emerald">
    <h3 class="text-emerald-300 mb-2">Budget 100 % Open-Source</h3>
    <table>
      <thead><tr><th>Bloc</th><th>Prévu</th><th>Engagé</th></tr></thead>
      <tbody>
        <tr><td>Bloc 1 · Pilotage</td><td>25 k€</td><td>23.5 k€</td></tr>
        <tr><td>Bloc 2 · Collecte &amp; API</td><td>45 k€</td><td>44.0 k€</td></tr>
        <tr><td>Bloc 3 · OMEGA BI</td><td>55 k€</td><td>52.5 k€</td></tr>
        <tr><td>Bloc 4 · IoT (V2)</td><td>55 k€</td><td>0 k€</td></tr>
        <tr class="font-bold text-emerald-300"><td>Total</td><td>180 k€</td><td>120 k€</td></tr>
      </tbody>
    </table>
  </div>
  <div class="space-y-3 text-xs">
    <div class="card card-cyan">
      <strong class="text-sky-300">Rituels &amp; Gouvernance</strong>
      <ul class="mt-1 list-disc pl-4 space-y-1 text-slate-300">
        <li><strong>Scrum Board</strong> : tableau agile de suivi des tâches par sprint (2 sem.)</li>
        <li>Point hebdo tech (PR, risques)</li>
        <li><strong>CoSu mensuel</strong> (<em>Comité de Suivi</em>) : arbitrage Sponsor, budget &amp; jalons</li>
      </ul>
    </div>
    <div class="card card-violet">
      <strong class="text-violet-300">Encadrement SupervIT</strong>
      <ul class="mt-1 list-disc pl-4 space-y-1 text-slate-300">
        <li>Revue PR obligatoire + CI verte</li>
        <li>Clauses SLA (&lt; 4h), RGPD art. 28, RGESN</li>
      </ul>
    </div>
  </div>
</div>

<!--
Notes orales :
- 0 € de licences propriétaires (stack 100 % open-source).
- Définitions clés :
  * Scrum Board : tableau visuel agile (À faire / En cours / Revue / Terminé) qui suit l'avancement des tâches à chaque sprint de 2 semaines.
  * CoSu (Comité de Suivi) : instance mensuelle avec le sponsor (Direction) pour valider le budget consommé, les risques majeurs et les jalons Go/No-Go (J1 à J4).
  * SLA (Service Level Agreement) : accord contractuel de niveau de service — ici temps de réaction/rétablissement < 4h imposé au prestataire SupervIT (et fraîcheur < 24h côté pipeline BI).
- RACI complet, plan de communication et trame Kick-off E3 documentés dans docs/05_planification_pilotage_communication.md.
-->

---
class: section-slide
title: Bloc 2 — Collecte, Silver, Staging & API
---

<div class="h-full flex flex-col justify-center">
  <span class="badge badge-cyan w-fit mb-4">Partie 2 · Focus Technique</span>
  <h1 class="!text-5xl !font-black mb-4">BLOC 2 — Collecte, Silver, Staging &amp; API</h1>
  <div class="flex flex-wrap gap-2 mt-2">
    <span class="badge badge-amber">C8 · 5 Sources</span>
    <span class="badge badge-cyan">C9 · SQL</span>
    <span class="badge badge-emerald">C10 · Silver</span>
    <span class="badge badge-violet">C11 · Staging</span>
    <span class="badge badge-coral">C12 · API REST</span>
  </div>
  <div class="mt-6">
    <img src="/assets/logos_bloc2.svg" alt="Logos Python, SeaweedFS S3, DuckDB, Parquet, PostgreSQL, FastAPI, PyJWT" class="w-full max-h-[76px] object-contain object-left" />
  </div>
</div>

<!--
Transition vers le Bloc 2 en annonçant les technologies mobilisées sur toute la chaîne de collecte, nettoyage, staging et exposition API.
-->

---

# Architecture globale — Vue d'ensemble (TO BE)

<span class="badge badge-cyan mb-2">C3 · De la collecte à l'API &amp; au Gold (OMEGA BI)</span>

<div class="mt-2 flex justify-center">
  <img src="/assets/architecture_globale.svg" alt="Architecture globale DATA CORE (TO BE)" class="w-full max-h-[420px] object-contain rounded-xl border border-slate-700/60" />
</div>

<!--
SLIDE CLÉ — Dérouler à l'oral de gauche à droite :
1. 5 sources hétérogènes (C8) : FluxPro Postgres, TransFlow REST, Scraping HTML, 3 CSV clients, Historique 25k.
2. Bronze (SeaweedFS S3) : données brutes immuables, partitionnées par ingestion_date, purge RGPD 30j.
3. Silver (DuckDB + Parquet sur S3) : nettoyage, dédoublonnage, SHA-256 RGPD, troncature à la ville.
4. Staging (PostgreSQL staging_db) : 12 tables MERISE (zone ODS propre).
5. Deux branches en sortie :
   - Haute : Omega Data API (FastAPI + JWT/RBAC 3 rôles) pour la Data Science / apps.
   - Basse : Gold / OMEGA BI (étoile Kimball + SCD2 via postgres_fdw) → Metabase + backups.
6. Airflow orchestre l'ensemble quotidiennement.
-->

---

# Stack technique &amp; Infrastructure Docker

<span class="badge badge-cyan mb-2">1 commande pour tout démarrer · Séparation Prod / Dev</span>

<div class="grid grid-cols-5 gap-4 mt-2 text-xs items-center">
  <div class="col-span-3 space-y-2.5">
    <div class="flex justify-center">
      <img src="/assets/docker.png" alt="Terminal docker compose up -d lançant les 9 conteneurs DATA CORE" class="w-full max-h-[210px] object-contain rounded-xl border border-slate-700/70" />
    </div>
    <div class="card card-cyan py-2">
      <ul class="list-disc pl-4 space-y-1 text-slate-200">
        <li><strong><code>docker-compose.yml</code> (prod)</strong> : Postgres 16, SeaweedFS, Airflow (×3), Metabase, Omega API.</li>
        <li><strong><code>docker-compose.override.yml</code> (dev)</strong> : fusionné auto en local → ajoute <strong>Adminer</strong> (<code>:8081</code>) &amp; <strong>Mock TransFlow</strong> (<code>:5050</code>).</li>
      </ul>
    </div>
  </div>
  <div class="col-span-2 card card-emerald">
    <h3 class="text-emerald-300 mb-2">Outillage Python moderne</h3>
    <ul class="list-disc pl-4 space-y-2 text-slate-200">
      <li><strong>Python 3.12 + <code>uv</code></strong> : résolution rapide &amp; <code>uv.lock</code> reproductible.</li>
      <li><strong><code>ruff</code></strong> : lint &amp; règles imports en Rust.</li>
      <li><strong>SeaweedFS (S3)</strong> : Data Lake léger, API S3 standard.</li>
      <li><strong>DuckDB + Parquet</strong> : ETL fichiers sur S3, sobre (RGESN).</li>
      <li><strong>PostgreSQL 16</strong> : stockage persistant, droits SQL &amp; backups.</li>
    </ul>
  </div>
</div>

<!--
Notes orales :
- Insister sur la reproductibilité : n'importe quel développeur ou serveur clone le dépôt, copie .env.example et s3.example.json, lance 'docker compose up -d --build', et toute l'infrastructure (8 services sur le réseau datacore_net) est opérationnelle.
- Expliquer l'intérêt de docker-compose.override.yml : en production, on lance 'docker compose -f docker-compose.yml up -d' sans embarquer Adminer ni l'API mock de dev.
-->

---

# Workflow Git &amp; CI/CD

<div class="mt-3 flex justify-center">
  <img src="/assets/git_workflow.svg" alt="Cycle Git : branche feat, commits, Pull Request, CI GitHub Actions (Ruff, Pytest, Docker), merge vers main si succès ou retour branche si échec" class="w-full max-h-[300px] object-contain rounded-xl border border-slate-700/60" />
</div>

<div class="grid grid-cols-3 gap-3 mt-4 text-xs text-center">
  <div class="card card-cyan py-2"><strong class="text-sky-300">1 Feature = 1 Branche</strong><br/>Zéro push direct sur <code>main</code></div>
  <div class="card card-emerald py-2"><strong class="text-emerald-300">PR bloquée si CI rouge</strong><br/>Correction + repush relance la CI</div>
  <div class="card card-amber py-2"><strong class="text-amber-300">Zéro secret committé</strong><br/><code>.env</code>, <code>s3.json</code>, <code>*.dump</code> ignorés</div>
</div>

<!--
Notes orales :
- Cycle systématique appliqué sur tout le projet :
  1. Création d'une branche dédiée (feat/ingest, feat/silver, feat/staging, feat/api, feat/dwh, feat/airflow, docs/...).
  2. Commits atomiques au format Conventional Commits.
  3. Ouverture d'une Pull Request vers main qui déclenche automatiquement GitHub Actions (Ruff + 76 tests Pytest + validation Docker Compose).
  4. Si la CI échoue (ex. bug d'env manquant détecté en CI sur feat/api !), on corrige sur la même branche et on repush : la PR se met à jour automatiquement. On ne merge que quand tout est vert.
-->

---

# C8 — Les 5 sources de données vers Bronze

<span class="badge badge-amber mb-2">Couverture intégrale C8 · Ingestion automatisée</span>

<div class="mt-1 flex justify-center">
  <img src="/assets/sources_c8.svg" alt="5 sources C8 vers SeaweedFS Bronze" class="w-full max-h-[380px] object-contain rounded-xl border border-slate-700/60" />
</div>

<div class="text-xs text-slate-400 text-center mt-2">
  <strong class="text-sky-300">Rappel C9 :</strong> requêtes SQL documentées dans <code>sql/queries/</code> (extractions FluxPro + analytics Historique Parquet).
</div>

<!--
Notes orales :
- Couvre les 5 sources demandées par C8 : SGBD, API REST, Scraping HTML, Fichiers plats CSV, Historique volumineux (25 000 lignes).
- NE PAS OUBLIER C9 : mentionner les 2 scripts SQL documentés dans sql/queries/ (commandes/stocks/expéditions FluxPro + KPI analytiques sur l'historique Parquet).
-->

---

# C8 — Principes d'ingestion &amp; stockage Bronze

<span class="badge badge-amber mb-3">src/ingestion/ · src/utils/s3_client.py</span>

<div class="grid grid-cols-3 gap-4 mt-3 text-xs">
  <div class="card card-cyan">
    <h3 class="text-sky-300 mb-2">1. Collecte adaptée par source</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li><strong>FluxPro</strong> : export SQL natif en streaming</li>
      <li><strong>TransFlow</strong> : API paginée + clé <code>X-API-Key</code></li>
      <li><strong>Portail</strong> : scraping HTML (<code>BeautifulSoup4</code>)</li>
      <li><strong>CSV</strong> : lecture directe dossiers clients &amp; historique</li>
    </ul>
  </div>
  <div class="card card-amber">
    <h3 class="text-amber-300 mb-2">2. Stockage S3 immuable</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li>Client mutualisé <code>S3Client</code> (<code>boto3</code>)</li>
      <li>Upload en mémoire (0 fichier temp)</li>
      <li>Partition Hive <code>ingestion_date=</code></li>
      <li><strong>Idempotent</strong> : ré-exécutable sans doublon</li>
    </ul>
  </div>
  <div class="card card-coral">
    <h3 class="text-rose-300 mb-2">3. Conformité &amp; Tests</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li><strong>Lifecycle Policy 30 jours</strong> sur <code>bronze</code> (RGPD)</li>
      <li>Données brutes isolées (accès Data Eng.)</li>
      <li><strong>30 tests unitaires</strong> Pytest verts</li>
    </ul>
  </div>
</div>

<!--
Notes orales (détails techniques à développer librement à l'oral) :
- FluxPro (extract_fluxpro.py) : découverte dynamique des 7 tables via information_schema, export via COPY table TO STDOUT WITH (FORMAT CSV, HEADER TRUE) en streaming par chunks dans BytesIO (protection anti-injection via psycopg.sql.Identifier).
- TransFlow API (extract_transflow.py) : requests.Session, gère aussi bien les endpoints liste simple (transporteurs) que paginés page/total_pages (tournees, livraisons).
- Scraping (scrap_transflow.py) : BeautifulSoup4 parse la liste /colis puis chaque page détail /colis/<tracking_number> pour récupérer statut et heure réelle, stocké en JSON dans s3://bronze/scraping/.
- S3Client (s3_client.py) : ensure_bucket_exist(bucket, retention_day=30) crée le bucket et pose la règle de purge automatique à 30j sur SeaweedFS (API S3 standard, portable AWS/Scaleway).
-->

---

# C10 — Couche Silver : DuckDB + Parquet sur S3

<span class="badge badge-emerald mb-3">Nettoyage SQL sur fichiers · Sans cluster lourd</span>

<div class="grid grid-cols-3 gap-4 mt-4 text-xs">
  <div class="card card-emerald">
    <h3 class="text-emerald-300 mb-2">1. Direct S3 (<code>httpfs</code>)</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li>Lit <code>s3://bronze/</code> (CSV / JSON)</li>
      <li>Nettoie &amp; type en <strong>SQL DuckDB</strong></li>
      <li>Écrit <code>s3://silver/*.parquet</code></li>
      <li>0 fichier intermédiaire local</li>
    </ul>
  </div>
  <div class="card card-cyan">
    <h3 class="text-sky-300 mb-2">2. Format Apache Parquet</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li><strong>Schéma typé intégré</strong> (DATE, INT, BOOL)</li>
      <li>Compression forte (<strong>~75 %</strong> vs CSV)</li>
      <li>Partitionnable (ex. <code>annee=</code>)</li>
      <li>Lecture rapide sélective par colonne</li>
    </ul>
  </div>
  <div class="card card-amber">
    <h3 class="text-amber-300 mb-2">3. Traçabilité &amp; Sobriété</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li>Logs <code>raw → clean (dropped)</code></li>
      <li>Moteur in-process (pas de Spark)</li>
      <li>Adapté à ~37k lignes (RGESN)</li>
    </ul>
  </div>
</div>

<!--
Notes orales :
- Pourquoi Parquet plutôt que CSV en Silver ?
  1. Le CSV ne stocke pas les types (tout est texte), alors que Parquet embarque le schéma strict (DATE, DOUBLE, BOOLEAN).
  2. Le format colonnaire compresse beaucoup mieux (des valeurs semblables sont stockées côte à côte -> ~75 % plus léger) et permet de ne lire que les colonnes utiles (ex. calculer AVG(cout_transport_eur) sans lire les autres colonnes).
- Pourquoi DuckDB ? Moteur analytique embarqué en SQL pur : pas besoin de déployer un cluster Spark de plusieurs Go de RAM pour 37 000 lignes (éco-conception RGESN).
-->

---

# C10 — Fusion API + Scraping (`transform_transflow.py`)

<span class="badge badge-emerald mb-2">UNION ALL BY NAME · QUALIFY ROW_NUMBER()</span>

<div class="mt-2 flex justify-center">
  <img src="/assets/fusion_transflow.svg" alt="Fusion API TransFlow (1100 lignes) et Scraping (40 lignes) via UNION ALL BY NAME puis QUALIFY ROW_NUMBER = 1 donnant 1100 livraisons uniques en Silver" class="w-full max-h-[340px] object-contain rounded-xl border border-slate-700/60" />
</div>

<div class="card mt-3 text-xs text-center text-slate-300">
  <strong>Résultat réel :</strong> 1 100 API + 40 Scraping = 1 140 empilées → <strong>1 100 livraisons uniques</strong> (40 doublons fusionnés, priorité API).
</div>

<!--
Notes orales :
- Deux sources différentes pour les livraisons : l'API TransFlow (fiable, avec id interne) et le portail HTML scrapé (sans id interne, et avec '-' sur heure_reelle -> nettoyé par NULLIF(heure_reelle, '-')).
- UNION ALL BY NAME aligne les colonnes par leur nom (id vaut NULL côté scraping).
- QUALIFY ROW_NUMBER() OVER (PARTITION BY tracking_number ORDER BY CASE WHEN source='api' THEN 1 ELSE 2 END) = 1 garde 1 seule ligne par colis en donnant toujours la priorité à l'API.
-->

---

# C10 — Privacy by Design (RGPD dès Silver)

<span class="badge badge-coral mb-3">Pseudonymisation &amp; Minimisation</span>

<div class="grid grid-cols-5 items-center gap-2 mt-3 text-xs">
  <div class="card card-coral col-span-2">
    <strong class="text-rose-300">Bronze (PII en clair · 30j)</strong>
    <ul class="mt-2 list-disc pl-4 space-y-1.5 text-slate-300">
      <li><code>contact</code> (email / tél.)</li>
      <li><code>chauffeur</code> (nom complet)</li>
      <li><code>adresse</code> (rue + numéro)</li>
    </ul>
  </div>
  <div class="pipe-arrow text-emerald-400">⟶</div>
  <div class="card card-emerald col-span-2">
    <strong class="text-emerald-300">Silver / Staging / DWH</strong>
    <ul class="mt-2 list-disc pl-4 space-y-1.5 text-slate-200">
      <li><strong><code>sha256(contact)</code></strong> → <code>contact_hash</code></li>
      <li><strong><code>sha256(chauffeur)</code></strong> → <code>chauffeur_hash</code></li>
      <li><strong><code>ville_livraison</code></strong> uniquement</li>
    </ul>
  </div>
</div>

<div class="card mt-4 text-xs text-center text-slate-300">
  <strong>0 donnée nominative en clair</strong> au-delà de Bronze · les agrégations par chauffeur restent possibles via le hash.
</div>

<!--
Notes orales :
- Différence clé RGPD / CNIL :
  * Anonymisation = irréversible (impossible de retrouver la personne, même en croisant d'autres données -> sort du champ du RGPD).
  * Pseudonymisation = remplace l'identifiant direct par un hash (SHA-256), mais reste potentiellement ré-identifiable si on possède la table source ou par attaque dictionnaire sur un petit nombre de chauffeurs -> RESTE soumise au RGPD !
- C'est pourquoi on cumule plusieurs mesures RGPD : pseudonymisation SHA-256 + minimisation (ville seule, art. 5) + purge automatique Bronze à 30 jours + cloisonnement des accès (RBAC API + GRANT SQL).
- Perspective prod : passer à HMAC-SHA256 avec clé secrète dans un Vault pour bloquer toute attaque par dictionnaire.
-->

---

# C10 — Harmonisation des 3 fichiers clients

<span class="badge badge-emerald mb-2">src/transformation/transform_clients.py</span>

<div class="grid grid-cols-3 gap-3 mt-2 text-xs">
  <div class="card card-cyan">
    <strong class="text-sky-300">NordDrive</strong>
    <div class="text-lg font-extrabold text-slate-100 my-1">1 479 → 1 410</div>
    <div class="text-rose-300 text-[11px]">69 lignes écartées</div>
    <div class="text-slate-400 mt-1">Dates ISO · doublons · <code>qte &le; 0</code></div>
  </div>
  <div class="card card-amber">
    <strong class="text-amber-300">FreshMarket</strong>
    <div class="text-lg font-extrabold text-slate-100 my-1">1 288 → 1 256</div>
    <div class="text-rose-300 text-[11px]">32 lignes écartées</div>
    <div class="text-slate-400 mt-1"><code>poids_g / 1000</code> · <code>OUI/NON → BOOL</code></div>
  </div>
  <div class="card card-violet">
    <strong class="text-violet-300">MedioTex</strong>
    <div class="text-lg font-extrabold text-slate-100 my-1">1 496 → 1 456</div>
    <div class="text-rose-300 text-[11px]">40 lignes écartées</div>
    <div class="text-slate-400 mt-1">Dates <code>DD-MM-YYYY</code> · corrompues</div>
  </div>
</div>

<div class="card card-emerald mt-4 text-xs text-center">
  <strong>Unification :</strong> parsing multi-formats (<code>try_strptime</code>) + fusion <strong><code>UNION ALL BY NAME</code></strong> → <strong>4 122 commandes clients propres</strong> en 1 Parquet unique.
</div>

<!--
Notes orales :
- Les 3 fichiers clients arrivent avec des colonnes, formats de dates (YYYY-MM-DD, DD/MM/YYYY, DD-MM-YYYY) et unités (grammes vs kg) différents.
- try_strptime([...]) teste les 3 formats en une seule fonction DuckDB.
- UNION ALL BY NAME fusionne les 3 tables nettoyées même si certaines colonnes sont spécifiques à un client (ex. chaine_froid_requise -> NULL pour les autres).
- Au total : 4 263 lignes brutes -> 4 122 propres (141 doublons ou lignes corrompues écartées).
-->

---

# C10 — Bilan Bronze → Silver &amp; Zone de quarantaine

<span class="badge badge-emerald mb-2">Volumes réels mesurés lors de l'exécution Airflow</span>

| Source | Lignes Bronze | Lignes Silver | Écart / Filtrage | Motif |
|---|---:|---:|---:|---|
| **FluxPro (7 tables)** | 6 812 | 6 812 | 0 | Données WMS déjà propres (typage vérifié) |
| **TransFlow (API + Scrap)** | 1 282 | 1 242 | **-40** | 40 doublons scraping fusionnés (priorité API) |
| **Fichiers Clients (×3)** | 4 263 | 4 122 | **-141** | Doublons, dates invalides, quantités &le; 0 |
| **Historique (2022–2026)** | 25 000 | 25 000 | 0 | Typage strict + partitionnement `annee` |
| **TOTAL PIPELINE** | **37 357** | **37 176** | **-181** | **99.5 % conservées · 100 % tracées** |

<div class="card card-amber mt-3 text-xs">
  <strong class="text-amber-300">Bonne pratique prod (évolution) — Zone de quarantaine (<code>s3://quarantine/</code>) :</strong>
  aujourd'hui les <strong>141 lignes clients rejetées</strong> sont comptées dans les logs ; en production, on les dériverait dans un bucket <strong>quarantaine</strong> (avec motif de rejet) pour audit métier et rejeu après correction.
</div>

<!--
Notes orales :
- Chiffres 100 % réels issus des logs de notre run Airflow !
- Parler spontanément de la zone de quarantaine (Dead Letter / Quarantine) montre une maturité Data Engineering pro : ne jamais "perdre silencieusement" les 141 lignes rejetées, mais les isoler pour alerter les clients NordDrive/FreshMarket/MedioTex.
-->

---

# C10 — Historique 25 000 lignes : Parquet partitionné

<span class="badge badge-emerald mb-2">src/transformation/transform_historique.py</span>

```sql
CREATE OR REPLACE TEMP TABLE silver_historique AS
SELECT DISTINCT
    CAST(id AS INTEGER) AS id, ...,
    EXTRACT(YEAR FROM CAST(date_expedition AS DATE))::INTEGER AS annee
FROM raw_historique
WHERE id IS NOT NULL AND date_expedition IS NOT NULL
  AND poids_kg > 0 AND cout_transport_eur >= 0;

COPY silver_historique TO 's3://silver/historique/expeditions'
(FORMAT PARQUET, PARTITION_BY (annee), OVERWRITE_OR_IGNORE);
```

<div class="grid grid-cols-3 gap-3 mt-3 text-xs text-center">
  <div class="card card-emerald py-2"><div class="kpi-val text-emerald-400">25 000</div><div class="kpi-lbl">Expéditions 2022–2026</div></div>
  <div class="card card-cyan py-2"><div class="kpi-val text-sky-400">5</div><div class="kpi-lbl">Dossiers <code>annee=2022..2026</code></div></div>
  <div class="card card-amber py-2"><div class="kpi-val text-amber-400">-75 %</div><div class="kpi-lbl">Volume Parquet vs CSV</div></div>
</div>

<!--
Explication ligne par ligne pour l'oral :
1. CREATE OR REPLACE TEMP TABLE silver_historique : table temporaire en mémoire dans DuckDB.
2. SELECT DISTINCT : supprime tout doublon exact.
3. CAST(... AS INTEGER/DATE/DOUBLE) + TRIM() : force des types propres (le CSV est tout en texte).
4. EXTRACT(YEAR FROM ...)::INTEGER AS annee : crée la colonne 'annee' qui servira de clé de partition.
5. WHERE ... : règles qualité (pas d'ID ou date nulle, poids strictement positif, coût >= 0).
6. COPY ... TO 's3://...' (FORMAT PARQUET, PARTITION_BY (annee), OVERWRITE_OR_IGNORE) : écrit directement sur SeaweedFS un sous-dossier par année (annee=2022/ ... annee=2026/). OVERWRITE_OR_IGNORE rend le script idempotent si on le relance le même jour !
-->

---

# C11 — Modèle Conceptuel de Données (MCD — MERISE)

<span class="badge badge-violet mb-2">Entités · Associations · Cardinalités</span>

<div class="mt-1 flex justify-center">
  <img src="/assets/mcd_staging.svg" alt="MCD MERISE d'Omega Logistics" class="w-full max-h-[420px] object-contain rounded-xl border border-slate-700/60" />
</div>

<!--
Notes orales :
- Vue conceptuelle métier indépendante du SGBD :
  * CLIENT possède (0,N) PRODUIT et passe (0,N) COMMANDE préparées par ENTREPOT.
  * COMMANDE contient (1,N) PRODUIT (association porteuse 'contenir' avec quantite -> table lignes_commande) et génère (0,N) EXPEDITION.
  * Relation 0,1 - 0,1 entre EXPEDITION (FluxPro) et LIVRAISON (TransFlow) sur tracking_number.
  * TRANSPORTEUR opère TOURNEE qui comprend LIVRAISON.
- Pourquoi ne PAS avoir fusionné 'commandes' (FluxPro WMS) et 'commandes_clients' (CSV clients) ?
  1. Grains différents : 'commandes' = 1 commande logistique globale (reliée à N lignes_commande) ; 'commandes_clients' = 1 ligne article avec des attributs spécifiques aux fichiers clients (chaine_froid_requise, poids_kg, urgence...).
  2. Rôles & fiabilité différents : FluxPro est le référentiel opérationnel interne (WMS), alors que les CSV sont déclaratifs côté clients (avec doublons/rejets) — les garder séparées permet de réconcilier ce que le client demande vs ce que l'entrepôt prépare !
-->

---

# C11 — Modèle Logique de Données (MLD — `staging_db`)

<span class="badge badge-violet mb-2">sql/staging/schema_staging.sql · 12 tables PostgreSQL (3NF)</span>

<div class="mt-1 flex justify-center">
  <img src="/assets/mld_staging.svg" alt="MLD PostgreSQL staging_db 12 tables" class="w-full max-h-[420px] object-contain rounded-xl border border-slate-700/60" />
</div>

<!--
Notes orales :
- Passage MCD -> MLD (12 tables dans le schéma public de staging_db) :
  * PK naturelle tracking_number sur livraisons (car id est NULL en scraping), jointure 1-à-1 avec expeditions.tracking_number UNIQUE.
  * commandes (WMS) et commandes_clients (CSV clients) restent distinctes car grains et colonnes différents.
  * Contraintes strictes : FK, UNIQUE, CHECK (quantite > 0), CHECK (source IN ('api','scraping')).
-->

---

# C11 — Chargement `Silver → Staging` (DuckDB `ATTACH` &amp; Lookups)

<span class="badge badge-violet mb-2">src/loading/loading_staging.py · Parquet S3 → PostgreSQL</span>

<div class="grid grid-cols-2 gap-4 mt-2">
  <div>

```sql
-- 1. Connexion directe de DuckDB vers PostgreSQL
ATTACH 'dbname=staging_db host=postgres ...'
    AS pg (TYPE POSTGRES);

-- 2. Résolution des FK par lookup SQL au chargement
INSERT INTO pg.historique (..., client_id, entrepot_id)
SELECT h.*, c.id, e.id
FROM read_parquet('s3://silver/historique/.../*.parquet') h
JOIN pg.clients   c ON c.nom  = h.client
JOIN pg.entrepots e ON e.code = h.entrepot;
```

  </div>
  <div class="space-y-2.5 text-xs">
    <div class="card card-cyan">
      <strong class="text-sky-300">DuckDB <code>ATTACH (TYPE POSTGRES)</code></strong>
      <p class="text-slate-200 mt-1">Lit directement <code>s3://silver/*.parquet</code> et écrit dans les <strong>12 tables PostgreSQL</strong> sans charger en Python.</p>
    </div>
    <div class="card card-emerald">
      <strong class="text-emerald-300">Lookups FK robustes</strong>
      <p class="text-slate-200 mt-1">Convertit les libellés texte (<code>client</code>, <code>entrepot</code>, <code>sku</code>) en vraies clés étrangères entières (résistant aux renommages).</p>
    </div>
    <div class="card card-amber">
      <strong class="text-amber-300">Idempotence &amp; Ordre FK</strong>
      <p class="text-slate-200 mt-1"><code>TRUNCATE ... RESTART IDENTITY CASCADE</code> puis chargement parents → enfants.</p>
    </div>
  </div>
</div>

<!--
Notes orales :
- Remplacer les noms texte par des FK entières protège contre les renommages futurs de clients/entrepôts.
- DuckDB attache staging_db via l'extension postgres et charge les 12 tables en ~1 seconde.
-->

---

# C12 — Omega Data API (FastAPI + SQLModel)

<span class="badge badge-coral mb-2">Exposition sécurisée de staging_db · OpenAPI :8000</span>

<div class="grid grid-cols-7 items-center gap-1 my-2 text-xs">
  <div class="pipe-box border-sky-400/50"><strong>Client HTTP</strong><br/><span class="text-[10px] text-slate-400">Bearer JWT</span></div>
  <div class="pipe-arrow">→</div>
  <div class="pipe-box border-rose-400/50"><strong>Router (×12)</strong><br/><span class="text-[10px] text-slate-400">RBAC · 401/403</span></div>
  <div class="pipe-arrow">→</div>
  <div class="pipe-box border-emerald-400/50"><strong>CRUD</strong><br/><span class="text-[10px] text-slate-400">SQLModel</span></div>
  <div class="pipe-arrow">→</div>
  <div class="pipe-box border-cyan-400/50"><strong>staging_db</strong><br/><span class="text-[10px] text-slate-400">PostgreSQL</span></div>
</div>

<div class="grid grid-cols-3 gap-4 mt-2 items-center">
  <div class="space-y-2 text-xs">
    <div class="card card-cyan py-2"><strong class="text-sky-300">12 endpoints métier</strong> + <code>/auth</code> + <code>/health</code></div>
    <div class="card card-coral py-2"><strong class="text-rose-300">Validation stricte</strong> · Pydantic v2 · <code>extra="forbid"</code> (<code>422</code>)</div>
    <div class="card card-emerald py-2"><strong class="text-emerald-300">Dockerisé + 31 tests</strong> isolés (SQLite mémoire)</div>
  </div>
  <div class="col-span-2 flex justify-center">
    <img src="/assets/swagger.png" alt="Interface OpenAPI Swagger d'Omega Data API" class="w-full max-h-[270px] object-contain rounded-xl border border-slate-700/70" />
  </div>
</div>

<!--
Notes orales :
- Architecture en couches : routers -> crud -> schemas -> security/deps.
- Conteneurisée dans src/api/Dockerfile (python:3.12-slim + uv --no-dev) + 31 tests FastAPI en CI.
- Point technique vécu : forward refs Pydantic v2 reconstruites via model_rebuild(_types_namespace) et relation 1-à-1 uselist=False sur Livraison <-> Expedition.
-->

---

# C12 — Schémas, Params &amp; Anti N+1 (SQLAlchemy)

<span class="badge badge-coral mb-2">Des schémas modulaires pilotés par les query params <code>with_*</code></span>

<div class="grid grid-cols-2 gap-4 mt-2 text-xs">
  <div class="space-y-2.5">
    <div class="card card-violet">
      <strong class="text-violet-300">Hiérarchie des 4 schémas SQLModel</strong>
      <div class="mt-1.5 font-mono text-[11px] text-slate-200 space-y-1">
        <div>1. <code>ClientBase</code> → champs métier communs</div>
        <div>2. <code>Client(table=True)</code> → ORM + <code>Relationship</code></div>
        <div>3. <code>ClientPublic</code> → réponse légère (+ <code>id</code>)</div>
        <div>4. <code>ClientDetails</code> → + relations optionnelles</div>
      </div>
    </div>
    <div class="card card-cyan">
      <strong class="text-sky-300"><code>QueryParams</code> (ex. <code>ClientQueryParams</code>)</strong>
      <p class="text-slate-200 mt-1">Hérite de <code>PaginationParams</code> (<code>limit</code>, <code>offset</code>, <code>extra="forbid"</code>) + booléens <code>with_produits</code>, <code>with_commandes</code>…</p>
    </div>
  </div>
  <div class="space-y-2.5">
    <div class="card card-amber">
      <strong class="text-amber-300">Par défaut (<code>with_* = False</code>) → <code>noload</code></strong>
      <p class="text-slate-200 mt-1"><strong>1 seule requête SQL</strong> + <code>response_model_exclude_none=True</code> → zéro donnée inutile sur le réseau.</p>
    </div>
    <div class="card card-cyan">
      <strong class="text-sky-300">Relation 1-à-1 / N-à-1 → <code>joinedload</code></strong>
      <p class="text-slate-200 mt-1">1 seul <code>LEFT JOIN</code> (ex. <code>?with_client=true</code> sur <code>/commandes</code>).</p>
    </div>
    <div class="card card-emerald">
      <strong class="text-emerald-300">Relation 1-à-N (listes) → <code>selectinload</code></strong>
      <p class="text-slate-200 mt-1">1 requête <code>WHERE id IN (...)</code> (ex. <code>?with_produits=true</code> sur <code>/clients</code>) → évite le problème <strong>N+1</strong> et le produit cartésien !</p>
    </div>
  </div>
</div>

<!--
Notes orales :
- Par défaut, aucune relation chargée (noload + response_model_exclude_none=True).
- ?with_produits=true déclenche selectinload (1 requête IN, évite le produit cartésien) ; un parent unique (ex. client d'une commande) utilise joinedload.
-->

---

# C12 — Sécurité : OAuth2 JWT (`HS256`) &amp; RBAC 3 rôles

<span class="badge badge-coral mb-2">src/api/security.py · Contrôle d'accès par rôles (RBAC)</span>

<div class="grid grid-cols-2 gap-4 mt-2 text-xs">
  <div class="card card-cyan">
    <h3 class="text-sky-300 mb-2">Chaîne de sécurité</h3>
    <ol class="list-decimal pl-4 space-y-1.5 text-slate-200">
      <li><code>POST /auth/token</code> → <code>secrets.compare_digest</code></li>
      <li>JWT <code>HS256</code> signé · <code>exp</code> UTC (30 min)</li>
      <li>Token absent/invalide → <strong><code>401 Unauthorized</code></strong></li>
      <li><code>require_roles(...)</code> sur chaque router → <strong><code>403 Forbidden</code></strong></li>
    </ol>
  </div>
  <div class="card card-coral">
    <h3 class="text-rose-300 mb-2">Matrice RBAC par groupe</h3>
    <table>
      <thead><tr><th>Périmètre</th><th>ADMIN</th><th>BI</th><th>ANALYSTE</th></tr></thead>
      <tbody>
        <tr><td><code>/health</code> · <code>/auth/token</code></td><td>Public</td><td>Public</td><td>Public</td></tr>
        <tr><td>Référentiels + WMS (7)</td><td class="text-emerald-300">200</td><td class="text-emerald-300">200</td><td class="text-emerald-300">200</td></tr>
        <tr><td>Historique &amp; Cmd clients (2)</td><td class="text-emerald-300">200</td><td class="text-emerald-300">200</td><td class="text-rose-400 font-bold">403</td></tr>
        <tr><td>Transport TMS RGPD (3)</td><td class="text-emerald-300">200</td><td class="text-rose-400 font-bold">403</td><td class="text-emerald-300">200</td></tr>
      </tbody>
    </table>
  </div>
</div>

<!--
Notes orales :
- RBAC = Role-Based Access Control (droits par groupes/rôles, conforme RGPD section 9.1).
- Whitelist explicite require_roles sur les 12 routers (moindre privilège).
- Timing attack & secrets.compare_digest : avec une comparaison classique '==', Python s'arrête dès le 1er caractère faux — un attaquant mesurant finement le temps de réponse (microsecondes sur des milliers d'essais) pourrait deviner le mot de passe caractère par caractère. secrets.compare_digest() compare en temps constant (parcourt toute la chaîne) et neutralise cette attaque.
- Évolution V2 pour clients externes : PostgreSQL Row-Level Security (RLS) + filtrage des expansions with_*.
-->

---
class: section-slide
title: Bloc 3 — Entrepôt OMEGA BI & MCO
---

<div class="h-full flex flex-col justify-center">
  <span class="badge badge-emerald w-fit mb-4">Partie 3 · Focus Technique</span>
  <h1 class="!text-5xl !font-black mb-4">BLOC 3 — Entrepôt OMEGA BI &amp; MCO</h1>
  <div class="flex flex-wrap gap-2 mt-2">
    <span class="badge badge-cyan">C13 · Kimball &amp; SK</span>
    <span class="badge badge-emerald">C14 · 2 Datamarts</span>
    <span class="badge badge-amber">C15 · ETL FDW</span>
    <span class="badge badge-violet">C16 · Backups &amp; SLA</span>
    <span class="badge badge-coral">C17 · SCD Type 2</span>
  </div>
  <div class="mt-6">
    <img src="/assets/logos_bloc3.svg" alt="Logos PostgreSQL FDW, psycopg v3, Metabase BI, pg_dump et pg_restore" class="w-full max-h-[76px] object-contain object-left" />
  </div>
</div>

<!--
Transition vers le Bloc 3 en présentant les briques techniques mobilisées pour OMEGA BI.
-->

---

# Staging / API vs Data Warehouse (OLTP vs OLAP)

<span class="badge badge-emerald mb-3">Deux usages complémentaires</span>

<div class="grid grid-cols-2 gap-4 mt-2 text-xs">
  <div class="card card-cyan">
    <h3 class="text-sky-300 mb-2"><code>staging_db</code> + API (Bloc 2)</h3>
    <ul class="text-slate-200 space-y-1.5 list-disc pl-4">
      <li>Modèle <strong>MERISE (3NF)</strong> · 12 tables</li>
      <li><strong>Usages applicatifs</strong> : portail suivi colis, notebook ML Data Science, connecteur/alerte ERP</li>
      <li><strong>Photo du jour</strong> (<code>TRUNCATE</code> quotidien — l'historisation est déléguée au DWH)</li>
    </ul>
  </div>
  <div class="card card-emerald">
    <h3 class="text-emerald-300 mb-2"><code>omega_bi</code> DWH (Bloc 3)</h3>
    <ul class="text-slate-200 space-y-1.5 list-disc pl-4">
      <li>Modèle <strong>Kimball en étoile</strong> · 2 Datamarts</li>
      <li><strong>Usage décisionnel</strong> : KPI, agrégations &amp; dashboards <strong>Metabase</strong></li>
      <li><strong>Historisé (SCD Type 2)</strong> + droits SQL (<code>GRANT</code>) + SLA &amp; backups</li>
    </ul>
  </div>
</div>

<div class="card mt-4 text-xs text-center text-amber-200">
  <strong>Choix PostgreSQL :</strong> natif Metabase, droits par datamart (<code>GRANT</code>), <code>pg_dump</code> · portable vers ClickHouse / BigQuery si &gt; 10M lignes.
</div>

<!--
Notes orales :
- Qu'est-ce que la 3NF (Troisième Forme Normale) ? Chaque table représente 1 entité métier sans redondance : 1NF (valeurs atomiques), 2NF (toute colonne dépend de toute la clé primaire), 3NF (aucune dépendance transitive entre colonnes non-clés — ex. on ne stocke pas le nom ou le secteur du client dans commandes, seulement client_id). Avantage : intégrité parfaite en écriture/API ; inconvénient : beaucoup de JOIN pour les KPI -> d'où le modèle en étoile dénormalisé (Kimball) côté DWH.
- Usages applicatifs concrets de l'API : un Data Scientist récupère un dataset JSON paginé pour entraîner un modèle prédictif de retard ; une appli web interne ou un service d'alerte interroge GET /livraisons/TRK-xxx sans avoir d'accès SQL direct à Postgres.
- Pourquoi staging_db ne garde pas d'historique ? C'est une zone de transit/ODS rafraîchie chaque jour (TRUNCATE CASCADE) pour refléter l'état opérationnel courant ; l'historisation temporelle (SCD2) est la responsabilité exclusive du Data Warehouse omega_bi.
- GRANT = commande SQL qui accorde un droit à un rôle ; SLA = engagements de fraîcheur (< 24h) et qualité tracés dans etl_logs.
-->

---

# C13 — Schéma en étoile Kimball (`omega_bi`)

<span class="badge badge-emerald mb-2">sql/dwh/schema_dwh.sql · 3 Faits au centre · 5 Dimensions autour</span>

<div class="mt-1 flex justify-center">
  <img src="/assets/kimball_star.svg" alt="Schéma en étoile Kimball sobre : 3 tables de faits en vert au centre entourées de 5 dimensions sobres" class="w-full max-h-[415px] object-contain rounded-xl border border-slate-700/60" />
</div>

<!--
Notes orales :
- Au centre en vert : les 3 tables de FAITS qui portent les métriques chiffrées (quantités, poids, délais, coûts).
- Autour en gris ardoise : les 5 DIMENSIONS conformées (partagées entre plusieurs faits) qui servent d'axes de filtre et de regroupement dans Metabase.
- fait_expedition unifie les 25 000 expéditions historiques + les 1 100 expéditions FluxPro = 26 100 lignes.
-->

---

# C13 — Pourquoi des Surrogate Keys (`*_sk`) &amp; choix Kimball ?

<span class="badge badge-emerald mb-3">Clés techniques vs clés métier</span>

<div class="grid grid-cols-2 gap-4 mt-2 text-xs">
  <div class="card card-cyan">
    <h3 class="text-sky-300 mb-2">Pourquoi des Surrogate Keys (<code>*_sk SERIAL</code>) ?</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li><strong>Obligatoire pour le SCD Type 2</strong> : un même <code>client_id = 2</code> a plusieurs lignes (<code>client_sk = 2</code> puis <code>client_sk = 4</code>).</li>
      <li><strong>Indépendance des sources</strong> : 0 collision d'IDs si un 2ᵉ WMS/TMS arrive demain.</li>
      <li><strong>Clé intelligente <code>dim_temps</code></strong> : entier <code>YYYYMMDD</code> (<code>20260115</code>), jointure rapide et lisible.</li>
    </ul>
  </div>
  <div class="space-y-3">
    <div class="card card-amber">
      <h3 class="text-amber-300 mb-1.5">Ligne sentinelle (<code>transporteur_sk = 0</code>)</h3>
      <p class="text-slate-200">L'historique 25k n'a pas de transporteur : pointer sur <code>0 ('Non renseigne')</code> évite tout <code>NULL</code> qui ferait disparaître les lignes lors d'un <code>INNER JOIN</code>.</p>
    </div>
    <div class="card card-emerald">
      <h3 class="text-emerald-300 mb-1.5">11 Index analytiques ciblés</h3>
      <p class="text-slate-200">Posés sur toutes les FK des faits (non indexées auto par Postgres) + index composite <code>(client_id, est_courant)</code> pour l'ETL SCD2.</p>
    </div>
  </div>
</div>

<!--
Notes orales :
- Sans surrogate key, impossible de stocker 2 versions d'un même client en SCD Type 2.
- Sans ligne sentinelle (Unknown Member), les 25 000 lignes historiques sans transporteur disparaîtraient sur un JOIN dans Metabase.
- Les 11 index sur FK accélèrent tous les GROUP BY / filtres Metabase.
-->

---

# C17 — Variation SCD Type 2 sur `dwh.dim_client`

<span class="badge badge-coral mb-3">Principe Kimball : conserver l'historique complet sans écraser le passé</span>

<div class="grid grid-cols-3 gap-4 mt-3 text-xs">
  <div class="card card-emerald">
    <div class="text-sm font-bold text-emerald-300 mb-2">1. Nouveau client</div>
    <p class="text-slate-200 leading-relaxed">
      Absent de <code>dim_client</code> → <strong><code>INSERT</code></strong> d'une nouvelle ligne :<br/>
      • nouveau <code>client_sk</code><br/>
      • <code>date_debut = aujourd'hui</code><br/>
      • <code>date_fin = NULL</code><br/>
      • <code>est_courant = TRUE</code>
    </p>
  </div>
  <div class="card card-amber">
    <div class="text-sm font-bold text-amber-300 mb-2">2. Client modifié</div>
    <p class="text-slate-200 leading-relaxed">
      Un attribut (<code>nom</code>, <code>secteur</code>, <code>code</code>) change → <strong>2 actions</strong> :<br/>
      1. <strong><code>UPDATE</code></strong> ancienne ligne : <code>date_fin = aujourd'hui</code>, <code>est_courant = FALSE</code><br/>
      2. <strong><code>INSERT</code></strong> nouvelle ligne avec <strong>nouveau <code>client_sk</code></strong> &amp; <code>est_courant = TRUE</code>
    </p>
  </div>
  <div class="card card-cyan">
    <div class="text-sm font-bold text-sky-300 mb-2">3. Client inchangé</div>
    <p class="text-slate-200 leading-relaxed">
      Aucune différence détectée (<code>IS DISTINCT FROM</code>) → <strong>aucune écriture</strong>.<br/><br/>
      Le chargement est <strong>100 % idempotent</strong> : relancer le pipeline ne crée aucun doublon.
    </p>
  </div>
</div>

<div class="card mt-4 text-xs text-center text-slate-300">
  <strong>Autres dimensions</strong> (<code>dim_site</code>, <code>dim_produit</code>, <code>dim_transporteur</code>) : <strong>SCD Type 1 (UPSERT)</strong> — mise à jour sur place en préservant les <code>*_sk</code>.
</div>

<!--
Notes orales + SQL exact si le jury demande l'implémentation (loading_dwh.py) :
1. UPDATE dwh.dim_client AS d SET date_fin = CURRENT_DATE, est_courant = FALSE FROM staging.clients AS c WHERE d.client_id = c.id AND d.est_courant = TRUE AND (d.code, d.nom, d.secteur) IS DISTINCT FROM (c.code, c.nom, c.secteur);
2. INSERT INTO dwh.dim_client (...) SELECT ... FROM staging.clients AS c WHERE NOT EXISTS (SELECT 1 FROM dwh.dim_client AS d WHERE d.client_id = c.id AND d.est_courant = TRUE);
- Astuce du WHERE NOT EXISTS : juste après l'UPDATE, les clients modifiés n'ont plus de ligne est_courant=TRUE -> cet INSERT gère donc D'UN SEUL COUP les nouveaux clients ET les nouvelles versions des clients modifiés !
- Pourquoi SCD Type 1 (UPSERT ON CONFLICT DO UPDATE) sur site/produit/transporteur ? On ne peut pas TRUNCATE (sinon on casse les *_sk liés aux faits), mais le métier n'a pas besoin d'historiser une correction de libellé produit ou de capacité palettes.
-->

---

# C17 — SCD Type 2 : Preuve Avant / Après

<span class="badge badge-coral mb-2">scripts/scd2_demo.py</span>

| `client_sk` | `client_id` | `code` | `nom` | `secteur` | `date_debut` | `date_fin` | `est_courant` |
|---:|---:|---|---|---|---|---|---|
| 1 | 1 | NORD | NordDrive | Automobile | 2026-12-16 | *NULL* | <span class="text-emerald-300 font-bold">TRUE</span> |
| **2** | 2 | FRSH | FreshMarket | Alimentaire | 2026-12-16 | <span class="text-amber-300 font-bold">2026-12-17</span> | <span class="text-rose-400 font-bold">FALSE</span> |
| **4** | 2 | FRSH | FreshMarket Bio | Distribution Bio | <span class="text-emerald-300 font-bold">2026-12-17</span> | *NULL* | <span class="text-emerald-300 font-bold">TRUE</span> |
| 3 | 3 | MEDI | MedioTex | Textile | 2026-12-16 | *NULL* | <span class="text-emerald-300 font-bold">TRUE</span> |

<div class="card mt-4 text-xs text-center text-emerald-200">
  Les anciens faits restent rattachés à <code>client_sk = 2</code> · les nouveaux prennent <code>client_sk = 4</code>.
</div>

<!--
Notes orales :
- Démonstration reproductible avec uv run python -m scripts.scd2_demo.
- En production, le chargement des faits passe en incrémental par date pour conserver intact le lien des anciens faits vers client_sk = 2.
-->

---

# C14 — 2 Datamarts &amp; Cloisonnement par rôles PostgreSQL

<span class="badge badge-emerald mb-2">Approche bottom-up · Vues SQL + <code>GRANT</code> par groupe</span>

<div class="grid grid-cols-5 gap-4 mt-2 items-center">
  <div class="col-span-2 space-y-3 text-xs">
    <div class="card card-cyan">
      <div class="flex justify-between items-center mb-1.5">
        <strong class="text-sky-300"><code>dm_commercial</code></strong>
        <span class="badge badge-cyan">role_commercial</span>
      </div>
      <ul class="list-disc pl-4 text-slate-200">
        <li><code>v_commandes</code></li>
        <li><code>v_expeditions_clients</code></li>
      </ul>
    </div>
    <div class="card card-emerald">
      <div class="flex justify-between items-center mb-1.5">
        <strong class="text-emerald-300"><code>dm_exploitation</code></strong>
        <span class="badge badge-emerald">role_exploitation</span>
      </div>
      <ul class="list-disc pl-4 text-slate-200">
        <li><code>v_expeditions</code> · <code>v_stocks</code></li>
        <li><code>v_etl_sla</code> (monitoring C16)</li>
      </ul>
    </div>
    <div class="card py-2 text-slate-300">Les vues lisent <code>dwh.*</code> sans exposer le schéma brut (<code>contact_hash</code> masqué).</div>
  </div>
  <div class="col-span-3 flex justify-center">
    <img src="/assets/role.png" alt="Preuve de cloisonnement des rôles PostgreSQL sur les datamarts" class="w-full max-h-[340px] object-contain rounded-xl border border-slate-700/70" />
  </div>
</div>

<!--
Notes orales :
- Commenter la capture role.png : avec SET ROLE role_commercial, SELECT sur dm_commercial passe, mais SELECT sur dm_exploitation ou dwh renvoie 'permission denied'.
- En production, chaque équipe dispose d'un compte rattaché à son rôle NOLOGIN (GRANT role_commercial TO svc_commercial).
-->

---

# C15 — Pipeline ETL `staging_db → omega_bi`

<span class="badge badge-amber mb-2">src/loading/loading_dwh.py · SQL ensembliste via <code>postgres_fdw</code></span>

<div class="mt-2 flex justify-center">
  <img src="/assets/etl_dwh.svg" alt="Pipeline ETL de gauche à droite : staging_db -> postgres_fdw -> 5 Dimensions (SCD1 + SCD2) -> 3 Faits (4186 commandes, 90 stocks, 26100 expéditions) -> Contrôles qualité et dwh.etl_logs" class="w-full max-h-[310px] object-contain rounded-xl border border-slate-700/60" />
</div>

<div class="card mt-3 text-xs text-center text-slate-300">
  <strong>Réconciliation exacte :</strong> <code>fait_expedition</code> = <strong>26 100</strong> lignes (= 25 000 historique + 1 100 FluxPro) dans une seule transaction SQL.
</div>

<!--
Notes orales :
- Parcourir le schéma de gauche à droite :
  1. postgres_fdw (Foreign Data Wrapper) monte staging_db dans omega_bi : 0 transit mémoire en Python.
  2. Les 5 dimensions sont chargées en premier (SCD1 par UPSERT ON CONFLICT, dim_client en SCD Type 2 sans jamais tronquer).
  3. Les 3 tables de faits récupèrent les surrogate keys (*_sk) sur est_courant = TRUE ; fait_expedition unifie FluxPro (via CTE poids_commandes) + Historique 25k (sentinelle 0).
  4. Contrôles qualité + journalisation automatique dans dwh.etl_logs.
-->

---

# C15 — Contrôles qualité automatiques (`run_quality_checks`)

<span class="badge badge-amber mb-3">Exécutés à chaque chargement · Rollback si anomalie critique</span>

<div class="grid grid-cols-3 gap-4 mt-4 text-xs">
  <div class="card card-coral">
    <div class="text-sm font-bold text-rose-300 mb-2">1. Unicité SCD2</div>
    <p class="text-slate-200">0 doublon de <code>client_id</code> actif (<code>est_courant = TRUE</code>) → sinon <code>ValueError</code>.</p>
  </div>
  <div class="card card-amber">
    <div class="text-sm font-bold text-amber-300 mb-2">2. Complétude</div>
    <p class="text-slate-200">Les 8 tables critiques (5 Dim + 3 Faits) doivent contenir <code>&gt; 0</code> ligne.</p>
  </div>
  <div class="card card-emerald">
    <div class="text-sm font-bold text-emerald-300 mb-2">3. Réconciliation</div>
    <p class="text-slate-200"><code>COUNT(fait_expedition)</code> vs <code>historique + expeditions</code> → tracé dans <code>etl_logs</code>.</p>
  </div>
</div>

<!--
Notes orales :
- Chaque contrôle est couvert par un test unitaire dans tests/test_dwh.py (cas nominal, doublon SCD2, table vide, écart de volume).
-->

---

# C16 — Journalisation SLA &amp; Sauvegardes (`omega_bi`)

<span class="badge badge-violet mb-2">dwh.etl_logs · scripts/backup_dwh.py</span>

<div class="grid grid-cols-2 gap-4 mt-2 text-xs">
  <div class="card card-cyan">
    <h3 class="text-sky-300 mb-2">Suivi SLA (<code>v_etl_sla</code>)</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li><code>log_etl()</code> trace chaque table : durée, lignes, statut.</li>
      <li>Exposé dans Metabase via <code>dm_exploitation.v_etl_sla</code>.</li>
      <li>Objectifs : fraîcheur <strong>&lt; 24h</strong> · run DWH <strong>&lt; 10 s</strong>.</li>
    </ul>
  </div>
  <div class="card card-emerald">
    <h3 class="text-emerald-300 mb-2">Backups <code>pg_dump (-Fc)</code> &amp; Restore</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li><strong>Implémenté</strong> (<code>scripts/backup_dwh.py</code>) : <code>backup_db_full()</code> + <code>backup_db_partial()</code> (<code>-n dwh</code>).</li>
      <li><strong>Restauration testée</strong> : <code>restore_db()</code> (dernier dump <code>FULL</code> + <code>pg_restore --clean --if-exists</code>, <strong>RTO &lt; 15 min</strong>).</li>
      <li><strong>Planification cible prod</strong> : partiel quotidien / complet hebdo (cron ou tâche Airflow).</li>
    </ul>
  </div>
</div>

<div class="card mt-3 text-xs text-center text-slate-300">
  Couvert par <strong>4 tests unitaires</strong> (<code>tests/test_dwh.py</code>) · dossier <code>backups/</code> exclu de Git.
</div>

<!--
Notes orales :
- Être transparent avec le jury : backup complet, backup partiel (-n dwh) et restauration automatique du dernier dump FULL sont codés, validés en conditions réelles sur datacore_postgres et testés par 4 tests unitaires. En prod, on branche ce script sur une tâche Airflow ou un cron (partiel quotidien / complet hebdo).
-->

---

# C14/C16 — Dashboards Metabase (Commercial &amp; Exploitation)

<span class="badge badge-emerald mb-2">http://localhost:3000 · Branché sur omega_bi</span>

<div class="grid grid-cols-5 gap-4 mt-2 items-center">
  <div class="col-span-2 space-y-3 text-xs">
    <div class="card card-cyan">
      <div class="text-sky-300 font-bold mb-1.5">Vue Commercial (<code>dm_commercial</code>)</div>
      <ul class="list-disc pl-4 space-y-1 text-slate-200">
        <li>Taux de service global (<strong>85,1 %</strong>)</li>
        <li>Délai moyen (<strong>2,17 j</strong>) &amp; Coût (<strong>1,2 M€</strong>)</li>
        <li>Volumes &amp; coûts par client / année</li>
      </ul>
    </div>
    <div class="card card-emerald">
      <div class="text-emerald-300 font-bold mb-1.5">Vue Exploitation (<code>dm_exploitation</code>)</div>
      <ul class="list-disc pl-4 space-y-1 text-slate-200">
        <li>Stocks par entrepôt &amp; catégorie</li>
        <li>Expéditions par site &amp; statut</li>
        <li>Suivi SLA ETL (<code>v_etl_sla</code>)</li>
      </ul>
    </div>
  </div>
  <div class="col-span-3 flex justify-center">
    <img src="/assets/metabase.png" alt="Dashboard Metabase OMEGA BI : Taux de service 85.1%, délai moyen 2.17j, coût 1.2M€, stocks et expéditions" class="w-full max-h-[375px] object-contain rounded-xl border border-slate-700/70" />
  </div>
</div>

<!--
Notes orales :
- Les 2 onglets matérialisent l'approche bottom-up par datamarts : Commercial pour la Direction/ventes, Exploitation + SLA pour les entrepôts et le Pôle Data.
- Prêt pour basculer en démo live sur http://localhost:3000 !
-->

---
class: section-slide
title: Partie 4 — Airflow, CI/CD & Perspectives
---

<div class="h-full flex flex-col justify-center">
  <span class="badge badge-violet w-fit mb-4">Partie 4 · DataOps &amp; Perspectives</span>
  <h1 class="!text-5xl !font-black mb-4">Airflow, CI/CD, Transverses &amp; V2</h1>
  <div class="mt-6">
    <img src="/assets/logos_dataops.svg" alt="Logos Apache Airflow, Docker Compose, GitHub Actions, Pytest, Ruff et uv" class="w-full max-h-[76px] object-contain object-left" />
  </div>
</div>

<!--
Transition vers la partie DataOps : orchestration Airflow, tests CI/CD, conformité transverse et perspectives V2.
-->

---

# Orchestration Apache Airflow 2.10 (`datacore_pipeline`)

<span class="badge badge-violet mb-2">dags/datacore_pipeline.py · 11 tâches · 2 TaskGroups</span>

<div class="mt-1 space-y-2">
  <div class="flex justify-center">
    <img src="/assets/airflow_dag.svg" alt="Graphe du DAG Airflow datacore_pipeline : 11 tâches vertes" class="w-full max-h-[205px] object-contain rounded-xl border border-slate-700/60" />
  </div>
  <div class="flex justify-center">
    <img src="/assets/airflow.png" alt="Interface Airflow : DAG datacore_pipeline actif, 2 runs réussis, 11 tâches au vert" class="w-full max-h-[95px] object-contain rounded-lg border border-slate-700/60 bg-white" />
  </div>
</div>

<div class="grid grid-cols-3 gap-3 mt-2.5 text-xs text-center">
  <div class="card py-1.5"><strong class="text-sky-300">Dépendances fines</strong><br/>Par source (sans barrière inutile)</div>
  <div class="card py-1.5"><strong class="text-emerald-300">Lazy imports</strong><br/>Imports dans chaque tâche</div>
  <div class="card py-1.5"><strong class="text-amber-300">Résilience &amp; Logs</strong><br/><code>@daily</code> · <code>retries=2</code> · Logs UI</div>
</div>

<!--
Notes orales :
- Dépendances fines : transform_fluxpro démarre immédiatement après extract_fluxpro sans attendre scrap_transflow.
- Lazy imports : mettre 'from src...' à l'intérieur des fonctions tâches (et non en haut du fichier DAG) évite que le Scheduler charge boto3/duckdb toutes les 30 secondes à chaque parsing du fichier !
- Dockerfile.airflow pré-installe les extensions DuckDB (httpfs + postgres) au build pour éviter les race conditions en parallèle sous LocalExecutor.
- Pour montrer tes logs en live dans Airflow : DAG -> Graph (ou Grid) -> clic sur une boîte verte (ex. transform_clients) -> onglet "Logs" !
-->

---

# Qualité : 76 Tests Pytest &amp; CI GitHub Actions

<span class="badge badge-emerald mb-3">.github/workflows/ci.yml · 100 % automatisé</span>

<div class="grid grid-cols-4 gap-3 my-3 text-center">
  <div class="card card-amber"><div class="kpi-val text-amber-400">30</div><div class="kpi-lbl">Extraction &amp; S3</div></div>
  <div class="card card-cyan"><div class="kpi-val text-sky-400">5</div><div class="kpi-lbl">Silver DuckDB</div></div>
  <div class="card card-coral"><div class="kpi-val text-rose-400">31</div><div class="kpi-lbl">API JWT &amp; RBAC</div></div>
  <div class="card card-emerald"><div class="kpi-val text-emerald-400">10</div><div class="kpi-lbl">DWH · SCD2 · Backups</div></div>
</div>

<div class="grid grid-cols-2 gap-3 mt-3 text-xs">
  <div class="card card-cyan py-2"><strong class="text-sky-300">Job 1 · <code>lint-and-test</code></strong> : <code>ruff check src dags api scripts tests</code> + 76 tests isolés (~3 s).</div>
  <div class="card card-emerald py-2"><strong class="text-emerald-300">Job 2 · <code>validate-docker</code></strong> : validation <code>docker compose config</code> (prod + dev override).</div>
</div>

<!--
Notes orales :
- Tous les tests tournent en CI sans dépendance Postgres ni SeaweedFS (SQLite mémoire pour FastAPI, mocks + tmp_path pour ETL et backups).
- La CI injecte .env depuis .env.example : zéro secret par défaut codé en dur dans config.py.
-->

---

# Transverses : RGPD · RGESN · RGAA

<span class="badge badge-cyan mb-3">Section 9 · Intégrés nativement dans le code</span>

<div class="grid grid-cols-3 gap-4 mt-3 text-xs">
  <div class="card card-coral">
    <h3 class="text-rose-300 mb-2">RGPD</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li>SHA-256 chauffeurs &amp; contacts</li>
      <li>Ville seule (<code>ville_livraison</code>)</li>
      <li>Purge Bronze 30j + registre</li>
      <li>Accès par groupes (API + PG)</li>
    </ul>
  </div>
  <div class="card card-emerald">
    <h3 class="text-emerald-300 mb-2">RGESN (Éco-conception)</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li>DuckDB in-process (vs Spark)</li>
      <li>Parquet compressé + pruning</li>
      <li>Images <code>alpine</code> / <code>slim</code></li>
      <li><code>noload</code> ORM + batch nocturne</li>
    </ul>
  </div>
  <div class="card card-cyan">
    <h3 class="text-sky-300 mb-2">RGAA (Accessibilité)</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li>Contrastes &ge; 4.5:1</li>
      <li>Labels texte (pas que couleur)</li>
      <li>Titres structurés + glossaire</li>
      <li>Zoom 200 % &amp; clavier OK</li>
    </ul>
  </div>
</div>

<!--
Notes orales :
- Chaque exigence transverse est réellement implémentée dans le code, pas seulement sur le papier.
- C'est quoi le "pruning" (élagage) avec Parquet ?
  * Partition pruning : comme l'historique est rangé dans annee=2022/ .. annee=2026/, une requête 'WHERE annee = 2025' ne lit QUE le dossier 2025 et ignore (élague) les 4 autres années sans même ouvrir les fichiers !
  * Column pruning : comme Parquet est colonnaire, un 'SELECT client, cout' ne lit que ces 2 colonnes et ignore toutes les autres.
  -> Moins d'I/O disque/réseau et moins de CPU = plus rapide et plus éco-conçu (RGESN).
-->

---

# Perspectives V2 — Bloc 4 : OMEGA LAKE (C18 → C21)

<span class="badge badge-violet mb-3">Phase 4 (S19–S24) · Montée en charge</span>

<div class="grid grid-cols-2 gap-4 mt-2 text-xs">
  <div class="card card-cyan">
    <h3 class="text-sky-300 mb-2">IoT &amp; Streaming temps réel</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li>Consommateur SSE <code>/api/stream/capteurs</code></li>
      <li>Température, RFID, GPS flotte, caméras</li>
      <li>Conformité CNIL géolocalisation salariés</li>
    </ul>
  </div>
  <div class="card card-emerald">
    <h3 class="text-emerald-300 mb-2">Gouvernance &amp; Scalabilité</h3>
    <ul class="list-disc pl-4 space-y-1.5 text-slate-200">
      <li>Zone de <strong>quarantaine</strong> (<code>s3://quarantine/</code>) &amp; catalogue (<strong>OpenMetadata</strong>)</li>
      <li>Accès clients externes via <strong>PostgreSQL RLS</strong></li>
      <li>Migration <strong>ClickHouse / BigQuery</strong> si &gt; 10M lignes</li>
    </ul>
  </div>
</div>

<!--
Notes orales :
- L'architecture livrée aujourd'hui (SeaweedFS S3, Parquet, Kimball SQL) est déjà prête à absorber la Phase 4 sans refonte.
-->

---
class: section-slide
title: Conclusion & Démonstration Live
---

<div class="h-full flex flex-col justify-between py-2">
  <div>
    <span class="badge badge-emerald mb-3">Conclusion</span>
    <h1 class="!text-4xl !font-black mb-1">Programme DATA CORE — Livré &amp; Opérationnel</h1>
    <p class="text-sm text-slate-300">17 compétences (Blocs 1, 2 &amp; 3) implémentées, testées et orchestrées.</p>
  </div>
  <div class="grid grid-cols-5 gap-2.5 my-4 text-center">
    <div class="card card-amber py-2.5"><div class="kpi-val text-amber-400">5</div><div class="kpi-lbl">Sources C8</div></div>
    <div class="card card-cyan py-2.5"><div class="kpi-val text-sky-400">12</div><div class="kpi-lbl">Tables &amp; Routes</div></div>
    <div class="card card-emerald py-2.5"><div class="kpi-val text-emerald-400">26.1k</div><div class="kpi-lbl">Expéditions BI</div></div>
    <div class="card card-violet py-2.5"><div class="kpi-val text-violet-400">11</div><div class="kpi-lbl">Tâches Airflow</div></div>
    <div class="card card-coral py-2.5"><div class="kpi-val text-rose-400">76</div><div class="kpi-lbl">Tests CI ✓</div></div>
  </div>
  <div class="card text-center text-xs">
    <strong class="text-sky-300">Démo Live :</strong> Airflow (<code>:8080</code>) · Swagger JWT/403 (<code>:8000/docs</code>) · SCD2 &amp; Backups · Metabase (<code>:3000</code>)
  </div>
</div>

<!--
CONCLUSION :
- Synthèse des 17 compétences livrées, puis passage sur la slide Merci / Questions.
-->

---
class: section-slide
title: Merci — Questions
---

<div class="h-full flex flex-col items-center justify-center text-center">
  <span class="badge badge-cyan mb-5">Questions</span>
  <h1 class="!text-6xl !font-black mb-4">Merci de votre attention !</h1>
  <p class="text-xl text-sky-300 font-semibold">Avez-vous des questions ?</p>
</div>

<!--
Rester détendu, proposer au jury de choisir ce qu'ils souhaitent voir en live : Airflow (Graph + Logs), Swagger (login BI -> 200 / 403), démo SCD2 ou Metabase !
-->
