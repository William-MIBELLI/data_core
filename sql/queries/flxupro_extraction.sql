-- ============================================================================
-- Compétence C9 : Requêtes SQL documentées d'extraction — WMS FluxPro
-- Base / Moteur : fluxpro_source (PostgreSQL 16)
-- ============================================================================

-- ============================================================================
-- Requête 1 : Synthèse des commandes par client et entrepôt
-- Objectif métier : Suivre le volume de commandes, d'articles et le poids total
--                   traité par client et par site logistique.
-- Tables          : commandes, clients, entrepots, lignes_commande, produits
-- ============================================================================
SELECT
    cl.code AS client_code,
    cl.nom AS client_nom,
    e.code AS entrepot_code,
    e.ville AS entrepot_ville,
    COUNT(DISTINCT c.id) AS nb_commandes,
    SUM(lc.quantite) AS total_unites,
    -- Poids total estimé = quantité commandée * poids unitaire du produit
    ROUND(SUM(lc.quantite * p.poids_kg), 2) AS poids_total_kg
FROM commandes AS c
INNER JOIN clients AS cl ON cl.id = c.client_id
INNER JOIN entrepots AS e ON e.id = c.entrepot_id
INNER JOIN lignes_commande AS lc ON lc.commande_id = c.id
INNER JOIN produits AS p ON p.id = lc.produit_id
GROUP BY cl.code, cl.nom, e.code, e.ville
ORDER BY cl.code, poids_total_kg DESC;


-- ============================================================================
-- Requête 2 : État des stocks par entrepôt, client et contrainte chaîne du froid
-- Objectif métier : Identifier les niveaux de stock par site, repérer les
--                   références sous température dirigée et les stocks faibles.
-- Tables          : stocks, entrepots, produits, clients
-- ============================================================================
SELECT
    e.code AS entrepot_code,
    e.ville AS entrepot_ville,
    cl.nom AS client_nom,
    p.sku,
    p.libelle AS produit_libelle,
    p.categorie,
    p.temperature_dirigee,
    s.quantite AS quantite_stock,
    ROUND(s.quantite * p.poids_kg, 2) AS poids_stock_kg,
    s.date_maj,
    CASE
        WHEN s.quantite < 50 THEN 'CRITIQUE'
        WHEN s.quantite < 150 THEN 'A_SURVEILLER'
        ELSE 'OK'
    END AS niveau_alerte
FROM stocks AS s
INNER JOIN entrepots AS e ON e.id = s.entrepot_id
INNER JOIN produits AS p ON p.id = s.produit_id
INNER JOIN clients AS cl ON cl.id = p.client_id
ORDER BY s.quantite ASC, e.code, p.sku;


-- ============================================================================
-- Requête 3 : Performance des expéditions et ponctualité par transporteur
-- Objectif métier : Mesurer le taux de service (OTIF / livraisons à l'heure)
--                   et le délai moyen réel par transporteur sur les colis livrés.
-- Tables          : expeditions
-- ============================================================================
SELECT
    transporteur,
    COUNT(*) AS nb_expeditions_totales,
    COUNT(*) FILTER (WHERE date_livraison_reelle IS NOT NULL) AS nb_livrees,
    COUNT(*) FILTER (WHERE date_livraison_reelle IS NULL) AS nb_en_cours,
    -- Délai moyen constaté (en jours) uniquement sur les expéditions livrées
    ROUND(
        AVG(date_livraison_reelle - date_expedition)
        FILTER (WHERE date_livraison_reelle IS NOT NULL),
        2
    ) AS delai_moyen_jours,
    -- Taux de ponctualité : livrées à ou avant la date prévue
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE date_livraison_reelle IS NOT NULL
              AND date_livraison_reelle <= date_livraison_prevue
        ) / NULLIF(COUNT(*) FILTER (WHERE date_livraison_reelle IS NOT NULL), 0),
        2
    ) AS taux_ponctualite_pct
FROM expeditions
GROUP BY transporteur
ORDER BY taux_ponctualite_pct DESC;


-- ============================================================================
-- Requête 4 : Taux d'occupation théorique et volume par entrepôt et statut
-- Objectif métier : Comparer l'activité opérationnelle (commandes par statut)
--                   et la capacité palettes de chaque site Omega Logistics.
-- Tables          : entrepots, commandes
-- ============================================================================
SELECT
    e.code AS entrepot_code,
    e.ville,
    e.capacite_palettes,
    c.statut AS statut_commande,
    COUNT(c.id) AS nb_commandes
FROM entrepots AS e
LEFT JOIN commandes AS c ON c.entrepot_id = e.id
GROUP BY e.code, e.ville, e.capacite_palettes, c.statut
ORDER BY e.code, nb_commandes DESC;
