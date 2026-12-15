-- ============================================================================
-- Compétence C9 : Requêtes SQL analytiques — Historique volumineux (2022–2026)
-- Source / Moteur : s3://silver/historique/expeditions/ (Parquet / DuckDB)
-- Prérequis       : Extension httpfs chargée + secret S3 SeaweedFS configuré
--                   (voir src/utils/duckdb_client.py)
-- ============================================================================

-- ============================================================================
-- Requête 1 : Évolution annuelle des performances transport par entrepôt
-- Objectif métier : Suivre sur 5 ans le volume, les délais, les coûts de
--                   transport et le taux d'anomalies (retards + incidents).
-- ============================================================================
SELECT
    annee,
    entrepot,
    COUNT(*) AS nb_expeditions,
    ROUND(AVG(delai_livraison_jour), 2) AS delai_moyen_jours,
    ROUND(AVG(cout_transport_eur), 2) AS cout_moyen_eur,
    ROUND(SUM(cout_transport_eur), 2) AS cout_total_eur,
    -- Taux d'anomalies = part des expéditions retardées ou en incident
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE statut IN ('Retardee', 'Incident'))
        / NULLIF(COUNT(*), 0),
        2
    ) AS taux_anomalie_pct
FROM read_parquet(
    's3://silver/historique/expeditions/annee=*/*.parquet',
    hive_partitioning = true
)
GROUP BY annee, entrepot
ORDER BY annee, entrepot;


-- ============================================================================
-- Requête 2 : Rentabilité et coût transport au kilo par client et catégorie
-- Objectif métier : Comparer le coût logistique unitaire (€/kg) et le poids
--                   moyen des expéditions selon les 3 clients (NordDrive,
--                   FreshMarket, MedioTex) et leur secteur produit.
-- ============================================================================
SELECT
    client,
    categorie_produit,
    COUNT(*) AS nb_expeditions,
    ROUND(SUM(poids_kg), 2) AS poids_total_kg,
    ROUND(AVG(poids_kg), 2) AS poids_moyen_kg,
    ROUND(SUM(cout_transport_eur), 2) AS cout_total_eur,
    -- Coût au kilogramme transporté (protection division par zéro via NULLIF)
    ROUND(
        SUM(cout_transport_eur) / NULLIF(SUM(poids_kg), 0),
        2
    ) AS cout_par_kg_eur,
    ROUND(AVG(delai_livraison_jour), 2) AS delai_moyen_jours
FROM read_parquet(
    's3://silver/historique/expeditions/annee=*/*.parquet',
    hive_partitioning = true
)
GROUP BY client, categorie_produit
ORDER BY cout_total_eur DESC;


-- ============================================================================
-- Requête 3 : Focus mensuel sur l'année 2025 (démonstration Partition Pruning)
-- Objectif métier : Analyser la saisonnalité mensuelle (pics d'activité et
--                   dérive des coûts/retards) sur une année précise.
-- Optimisation    : Grâce à hive_partitioning = true et PARTITION_BY (annee),
--                   DuckDB applique le partition pruning et ne lit que les
--                   fichiers Parquet de la partition annee=2025/.
-- ============================================================================
SELECT
    STRFTIME(date_expedition, '%Y-%m') AS mois,
    client,
    COUNT(*) AS nb_expeditions,
    ROUND(SUM(cout_transport_eur), 2) AS cout_mensuel_eur,
    ROUND(AVG(delai_livraison_jour), 2) AS delai_moyen_jours,
    COUNT(*) FILTER (WHERE statut = 'Incident') AS nb_incidents,
    COUNT(*) FILTER (WHERE statut = 'Retardee') AS nb_retardees
FROM read_parquet(
    's3://silver/historique/expeditions/annee=*/*.parquet',
    hive_partitioning = true
)
WHERE annee = 2025
GROUP BY mois, client
ORDER BY mois, client;
