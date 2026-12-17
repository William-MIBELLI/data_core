import logging
import time
from typing import LiteralString, cast

from psycopg import Connection, sql

from src.config import BASE_DIR, DWH_DB, POSTGRES_PASSWORD, POSTGRES_USER, STAGING_DB
from src.utils.db_client import get_connection, get_row_count
from src.utils.logger import setup_logging

logger = logging.getLogger(__name__)


def set_staging_fdw(con: Connection, staging_db: str = STAGING_DB):
    logger.info("Setuping FDW")
    con.execute("CREATE EXTENSION IF NOT EXISTS postgres_fdw;")

    con.execute(
        sql.SQL("""
            CREATE SERVER IF NOT EXISTS staging_srv
            FOREIGN DATA WRAPPER postgres_fdw
            OPTIONS (host 'localhost', port '5432', dbname {dbname});
            """).format(dbname=sql.Literal(staging_db))
    )

    con.execute(
        sql.SQL("""
            CREATE USER MAPPING IF NOT EXISTS FOR CURRENT_USER
            SERVER staging_srv
            OPTIONS (user {user}, password {password});
        """).format(
            user=sql.Literal(POSTGRES_USER),
            password=sql.Literal(POSTGRES_PASSWORD),
        )
    )

    con.execute("DROP SCHEMA IF EXISTS staging CASCADE;")
    con.execute("CREATE SCHEMA staging;")
    con.execute(
        """
        IMPORT FOREIGN SCHEMA public
        FROM SERVER staging_srv
        INTO staging;
        """
    )
    logger.info("Setup OK")

    return True


def log_etl(
    con: Connection,
    table_name: str,
    rows_loaded: int,
    duration_sec: float,
    status: str = "SUCCESS",
    message: str = "",
) -> None:
    con.execute(
        """
        INSERT INTO dwh.etl_logs (table_name, rows_loaded, duration_sec, status, message)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (table_name, rows_loaded, round(duration_sec, 4), status, message),
    )


def run_quality_checks(con: Connection) -> None:
    logger.info("Running DWH quality checks")

    row = con.execute(
        """
        SELECT COUNT(*)
        FROM (
            SELECT client_id
            FROM dwh.dim_client
            WHERE est_courant = TRUE
            GROUP BY client_id
            HAVING COUNT(*) > 1
        ) AS duplicates
        """
    ).fetchone()
    dup_clients = row[0] if row else 0
    if dup_clients > 0:
        raise ValueError(
            f"Quality check failed: {dup_clients} duplicate active client_id in dwh.dim_client"
        )

    critical_tables = [
        "dwh.dim_temps",
        "dwh.dim_site",
        "dwh.dim_produit",
        "dwh.dim_transporteur",
        "dwh.dim_client",
        "dwh.fait_commande",
        "dwh.fait_stock",
        "dwh.fait_expedition",
    ]
    for table in critical_tables:
        count = get_row_count(table=table, con=con)
        if count == 0:
            raise ValueError(f"Quality check failed: {table} is empty (0 rows)")

    exp_dwh = get_row_count(table="dwh.fait_expedition", con=con)
    exp_staging = get_row_count(table="staging.expeditions", con=con)
    hist_staging = get_row_count(table="staging.historique", con=con)
    expected_exp = exp_staging + hist_staging
    if exp_dwh != expected_exp:
        logger.warning(
            "fait_expedition count mismatch: dwh=%d vs staging=%d (expeditions=%d + historique=%d)",
            exp_dwh,
            expected_exp,
            exp_staging,
            hist_staging,
        )
    else:
        logger.info("fait_expedition count matches staging (%d rows)", exp_dwh)

    log_etl(
        con=con,
        table_name="quality_checks",
        rows_loaded=exp_dwh,
        duration_sec=0.0,
        status="SUCCESS",
        message=f"All checks passed (dup_clients=0, fait_expedition={exp_dwh}/{expected_exp})",
    )
    logger.info("DWH quality checks passed")


def load_dim_site(con: Connection) -> int:
    logger.info("Starting load dim_site")
    start = time.perf_counter()

    con.execute("""
                INSERT INTO dwh.dim_site (
                    entrepot_id,
                    code,
                    nom,
                    ville,
                    capacite_palettes
                )
                SELECT
                    e.id::INTEGER AS entrepot_id,
                    e.code::VARCHAR AS code,
                    e.nom::VARCHAR AS nom,
                    e.ville::VARCHAR AS ville,
                    e.capacite_palettes::INTEGER AS capacite_palettes
                FROM staging.entrepots AS e
                ON CONFLICT (entrepot_id)
                DO UPDATE SET
                    code = EXCLUDED.code,
                    nom = EXCLUDED.nom,
                    ville = EXCLUDED.ville,
                    capacite_palettes = EXCLUDED.capacite_palettes
                """)

    count = get_row_count(table="dwh.dim_site", con=con)
    log_etl(con, "dwh.dim_site", count, time.perf_counter() - start)
    logger.info("dim_site loaded : %d rows", count)

    return count


def load_dim_produit(con: Connection) -> int:
    logger.info("Starting load dim_produit")
    start = time.perf_counter()

    con.execute("""
                INSERT INTO dwh.dim_produit (
                    produit_id,
                    sku,
                    libelle,
                    categorie,
                    poids_kg,
                    temperature_dirigee
                )
                SELECT
                    p.id::INTEGER AS produit_id,
                    p.sku::VARCHAR AS sku,
                    p.libelle::VARCHAR AS libelle,
                    p.categorie::VARCHAR AS categorie,
                    p.poids_kg::DOUBLE PRECISION AS poids_kg,
                    p.temperature_dirigee::BOOLEAN AS temperature_dirigee
                FROM staging.produits AS p
                ON CONFLICT (produit_id)
                DO UPDATE SET
                    sku = EXCLUDED.sku,
                    libelle = EXCLUDED.libelle,
                    categorie = EXCLUDED.categorie,
                    poids_kg = EXCLUDED.poids_kg,
                    temperature_dirigee = EXCLUDED.temperature_dirigee
                """)

    count = get_row_count(table="dwh.dim_produit", con=con)
    log_etl(con, "dwh.dim_produit", count, time.perf_counter() - start)
    logger.info("dim_produit loaded : %d rows", count)

    return count


def load_dim_transporteur(con: Connection) -> int:
    logger.info("Starting load dim_transporteur")
    start = time.perf_counter()

    con.execute("""
                INSERT INTO dwh.dim_transporteur (
                    transporteur_id,
                    nom,
                    contact_hash
                )
                SELECT
                    t.id::INTEGER AS transporteur_id,
                    t.nom::VARCHAR AS nom,
                    t.contact_hash::VARCHAR AS contact_hash
                FROM staging.transporteurs AS t
                ON CONFLICT (transporteur_id)
                DO UPDATE SET
                    nom = EXCLUDED.nom,
                    contact_hash = EXCLUDED.contact_hash
                """)

    count = get_row_count(table="dwh.dim_transporteur", con=con)
    log_etl(con, "dwh.dim_transporteur", count, time.perf_counter() - start)
    logger.info("dim_transporteur loaded : %d rows", count)

    return count


def load_dim_temps(con: Connection) -> int:
    logger.info("Starting fill dim_temps")
    start = time.perf_counter()

    con.execute("""
        INSERT INTO dwh.dim_temps (
                temps_sk,
                date_complete,
                jour,
                mois,
                trimestre,
                annee,
                jour_semaine,
                mois_nom,
                est_weekend
            )
            SELECT
                TO_CHAR(d, 'YYYYMMDD')::INTEGER                                    AS temps_sk,
                d::DATE                                                            AS date_complete,
                EXTRACT(DAY FROM d)::INTEGER                                       AS jour,
                EXTRACT(MONTH FROM d)::INTEGER                                     AS mois,
                'T' || EXTRACT(QUARTER FROM d)::INTEGER                            AS trimestre,
                EXTRACT(YEAR FROM d)::INTEGER                                      AS annee,
                (ARRAY[
                    'Lundi', 'Mardi', 'Mercredi', 'Jeudi',
                    'Vendredi', 'Samedi', 'Dimanche'
                ])[EXTRACT(ISODOW FROM d)::INTEGER]                                AS jour_semaine,
                (ARRAY[
                    'Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin',
                    'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre'
                ])[EXTRACT(MONTH FROM d)::INTEGER]                                 AS mois_nom,
                EXTRACT(ISODOW FROM d) IN (6, 7)                                   AS est_weekend
            FROM generate_series(
                '2022-01-01'::date,
                '2027-12-31'::date,
                '1 day'::interval
            ) AS gs(d)
            ON CONFLICT (temps_sk) DO NOTHING;
                """)

    count = get_row_count(table="dwh.dim_temps", con=con)
    log_etl(con, "dwh.dim_temps", count, time.perf_counter() - start)
    logger.info("dim_temps loaded : %d rows", count)
    return count


def load_dim_client(con: Connection) -> int:
    logger.info("Starting load dim_client")
    start = time.perf_counter()

    con.execute("""
                UPDATE dwh.dim_client AS d
                SET
                    date_fin = CURRENT_DATE,
                    est_courant = FALSE
                FROM staging.clients AS c
                WHERE d.client_id = c.id
                AND d.est_courant = TRUE
                AND (d.code, d.nom, d.secteur) IS DISTINCT FROM (c.code, c.nom, c.secteur);
                """)

    con.execute("""
                INSERT INTO dwh.dim_client (
                    client_id, code, nom, secteur, date_debut, date_fin, est_courant
                )
                SELECT
                    c.id,
                    c.code,
                    c.nom,
                    c.secteur,
                    CURRENT_DATE,
                    NULL,
                    TRUE
                FROM staging.clients AS c
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM dwh.dim_client AS d
                    WHERE d.client_id = c.id
                    AND d.est_courant = TRUE
                );
                """)

    count = get_row_count(table="dwh.dim_client", con=con)
    log_etl(con, "dwh.dim_client", count, time.perf_counter() - start)
    logger.info("dim_client loaded : %d rows", count)

    return count


def load_facts(con: Connection) -> dict[str, int]:
    logger.info("Loading facts")

    con.execute("""
                TRUNCATE
                    dwh.fait_commande,
                    dwh.fait_expedition,
                    dwh.fait_stock
                RESTART IDENTITY
                """)

    start = time.perf_counter()
    con.execute("""
                INSERT INTO dwh.fait_commande (
                    commande_id,
                    client_sk,
                    produit_sk,
                    site_sk,
                    date_commande_sk,
                    quantite,
                    poids_total_kg,
                    statut
                )
                SELECT
                    sc.id::INTEGER AS commande_id,
                    dc.client_sk::INTEGER AS client_sk,
                    dp.produit_sk::INTEGER AS produit_sk,
                    ds.site_sk::INTEGER AS site_sk,
                    dt.temps_sk::INTEGER AS date_commande_sk,
                    slc.quantite::INTEGER AS quantite,
                    (slc.quantite * dp.poids_kg)::DOUBLE PRECISION AS poids_total_kg,
                    sc.statut::VARCHAR AS statut
                FROM staging.commandes AS sc
                INNER JOIN staging.lignes_commande AS slc ON slc.commande_id = sc.id
                INNER JOIN dwh.dim_client AS dc ON dc.client_id = sc.client_id AND dc.est_courant = TRUE
                INNER JOIN dwh.dim_produit AS dp ON dp.produit_id = slc.produit_id
                INNER JOIN dwh.dim_temps AS dt ON dt.date_complete = sc.date_commande
                INNER JOIN dwh.dim_site AS ds ON ds.entrepot_id = sc.entrepot_id
                """)
    commande_count = get_row_count(table="dwh.fait_commande", con=con)
    log_etl(con, "dwh.fait_commande", commande_count, time.perf_counter() - start)
    logger.info("fait_commande loaded : %d rows", commande_count)

    start = time.perf_counter()
    con.execute("""
                INSERT INTO dwh.fait_stock (
                    produit_sk,
                    site_sk,
                    client_sk,
                    date_maj_sk,
                    quantite
                )
                SELECT
                    dp.produit_sk::INTEGER AS produit_sk,
                    ds.site_sk::INTEGER AS site_sk,
                    dc.client_sk::INTEGER AS client_sk,
                    dt.temps_sk::INTEGER AS date_maj_sk,
                    sc.quantite::INTEGER AS quantite
                FROM staging.stocks AS sc
                INNER JOIN dwh.dim_produit AS dp ON dp.produit_id = sc.produit_id
                INNER JOIN dwh.dim_site AS ds ON ds.entrepot_id = sc.entrepot_id
                INNER JOIN staging.produits AS sp ON sp.id = dp.produit_id
                INNER JOIN dwh.dim_client AS dc ON dc.client_id = sp.client_id AND dc.est_courant = TRUE
                INNER JOIN dwh.dim_temps AS dt ON dt.date_complete = sc.date_maj
                """)
    stock_count = get_row_count(table="dwh.fait_stock", con=con)
    log_etl(con, "dwh.fait_stock", stock_count, time.perf_counter() - start)
    logger.info("fait_stock loaded : %d rows", stock_count)

    start = time.perf_counter()
    con.execute("""
                WITH poids_commandes AS (
                SELECT
                    slc.commande_id,
                    SUM(slc.quantite * dp.poids_kg)::DOUBLE PRECISION AS poids_kg,
                    MIN(dp.categorie) AS categorie_produit
                FROM staging.lignes_commande AS slc
                INNER JOIN dwh.dim_produit AS dp ON dp.produit_id = slc.produit_id
                GROUP BY slc.commande_id
            )
            INSERT INTO dwh.fait_expedition (
                source,
                commande_id,
                tracking_number,
                client_sk,
                site_sk,
                transporteur_sk,
                date_expedition_sk,
                date_livraison_prevue_sk,
                date_livraison_reelle_sk,
                categorie_produit,
                statut,
                delai_livraison_jour,
                poids_kg,
                cout_transport_eur,
                est_a_lheure
            )
            SELECT
                'fluxpro' AS source,
                sc.id AS commande_id,
                se.tracking_number,
                dc.client_sk,
                ds.site_sk,
                COALESCE(dtr.transporteur_sk, 0) AS transporteur_sk,
                dt_exp.temps_sk AS date_expedition_sk,
                dt_prev.temps_sk AS date_livraison_prevue_sk,
                dt_reel.temps_sk AS date_livraison_reelle_sk,
                pc.categorie_produit,
                se.statut,
                (se.date_livraison_reelle - se.date_expedition)::INTEGER AS delai_livraison_jour,
                pc.poids_kg,
                NULL::DOUBLE PRECISION AS cout_transport_eur,
                (se.date_livraison_reelle <= se.date_livraison_prevue) AS est_a_lheure
            FROM staging.expeditions AS se
            INNER JOIN staging.commandes AS sc ON sc.id = se.commande_id
            INNER JOIN dwh.dim_client AS dc ON dc.client_id = sc.client_id AND dc.est_courant = TRUE
            INNER JOIN dwh.dim_site AS ds ON ds.entrepot_id = sc.entrepot_id
            INNER JOIN dwh.dim_temps AS dt_exp ON dt_exp.date_complete = se.date_expedition
            LEFT JOIN dwh.dim_temps AS dt_prev ON dt_prev.date_complete = se.date_livraison_prevue
            LEFT JOIN dwh.dim_temps AS dt_reel ON dt_reel.date_complete = se.date_livraison_reelle
            LEFT JOIN poids_commandes AS pc ON pc.commande_id = sc.id
            LEFT JOIN staging.livraisons AS sl ON sl.tracking_number = se.tracking_number
            LEFT JOIN staging.tournees AS sto ON sto.id = sl.tournee_id
            LEFT JOIN dwh.dim_transporteur AS dtr ON dtr.transporteur_id = sto.transporteur_id;
                """)

    con.execute("""
                INSERT INTO dwh.fait_expedition (
                    source,
                    commande_id,
                    tracking_number,
                    client_sk,
                    site_sk,
                    transporteur_sk,
                    date_expedition_sk,
                    date_livraison_prevue_sk,
                    date_livraison_reelle_sk,
                    categorie_produit,
                    statut,
                    delai_livraison_jour,
                    poids_kg,
                    cout_transport_eur,
                    est_a_lheure
                )
                SELECT
                    'historique' AS source,
                    NULL AS commande_id,
                    NULL AS tracking_number,
                    dc.client_sk,
                    ds.site_sk,
                    0 AS transporteur_sk,
                    dt_exp.temps_sk AS date_expedition_sk,
                    NULL AS date_livraison_prevue_sk,
                    NULL AS date_livraison_reelle_sk,
                    sh.categorie_produit,
                    sh.statut,
                    sh.delai_livraison_jour,
                    sh.poids_kg,
                    sh.cout_transport_eur,
                    CASE
                        WHEN sh.statut = 'Livree' THEN TRUE
                        WHEN sh.statut IN ('Retardee', 'Incident') THEN FALSE
                        ELSE NULL
                    END AS est_a_lheure
                FROM staging.historique AS sh
                INNER JOIN dwh.dim_client AS dc ON dc.client_id = sh.client_id AND dc.est_courant = TRUE
                INNER JOIN dwh.dim_site AS ds ON ds.entrepot_id = sh.entrepot_id
                INNER JOIN dwh.dim_temps AS dt_exp ON dt_exp.date_complete = sh.date_expedition;
                """)
    expedition_count = get_row_count(table="dwh.fait_expedition", con=con)
    log_etl(con, "dwh.fait_expedition", expedition_count, time.perf_counter() - start)
    logger.info("fait_expedition loaded : %d rows", expedition_count)

    return {
        "fait_commande": commande_count,
        "fait_stock": stock_count,
        "fait_expedition": expedition_count,
    }


def init_dwh(dwh_db: str = DWH_DB, staging_db: str = STAGING_DB):
    logger.info("Starting init datawarehouse")

    with get_connection(db_name=dwh_db) as con:
        script_path = BASE_DIR / "sql" / "dwh" / "schema_dwh.sql"
        sql_script = script_path.read_text(encoding="utf-8")

        con.execute(cast(LiteralString, sql_script))

        set_staging_fdw(con=con, staging_db=staging_db)
        load_dim_temps(con=con)
        load_dim_site(con=con)
        load_dim_produit(con=con)
        load_dim_transporteur(con=con)
        load_dim_client(con=con)

        load_facts(con=con)
        run_quality_checks(con=con)

    logger.info("DWH init successfully done")


if __name__ == "__main__":
    setup_logging()
    init_dwh()
