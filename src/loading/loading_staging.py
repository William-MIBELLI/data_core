import logging
import time
from typing import LiteralString, cast

from src.config import (
    BASE_DIR,
    POSTGRES_HOST,
    POSTGRES_PASSWORD,
    POSTGRES_PORT,
    POSTGRES_USER,
    SILVER_BUCKET,
    STAGING_DB,
)
from src.utils.db_client import get_connection
from src.utils.duckdb_client import get_duckdb_client, log_insert_done, log_insert_start
from src.utils.logger import setup_logging

logger = logging.getLogger(__name__)

TABLES_AND_PATHS = {
    "entrepots": "fluxpro/entrepots.parquet",
    "clients": "fluxpro/clients.parquet",
    "transporteurs": "transflow/transporteurs.parquet",
    "produits": "fluxpro/produits.parquet",
    "tournees": "transflow/tournees.parquet",
    "commandes": "fluxpro/commandes.parquet",
    "lignes_commande": "fluxpro/lignes_commande.parquet",
    "expeditions": "fluxpro/expeditions.parquet",
    "stocks": "fluxpro/stocks.parquet",
    "livraisons": "transflow/livraisons.parquet",
}


def loading_staging(staging_db: str = STAGING_DB, silver_bucket: str = SILVER_BUCKET):
    logger.info("Starting staging_db load")

    start = time.perf_counter()

    total_count = 0
    with get_connection(db_name=staging_db) as con:
        schema_sql = cast(
            LiteralString,
            (BASE_DIR / "sql/staging/schema_staging.sql").read_text(encoding="utf-8"),
        )
        con.execute(schema_sql)

        logger.info("Truncate tables")
        con.execute("""
                    TRUNCATE TABLE
                    commandes_clients, historique, livraisons,
                    tournees, transporteurs, stocks, expeditions,
                    lignes_commande, commandes, produits, clients,
                    entrepots
                    RESTART IDENTITY CASCADE;
                    """)

    with get_duckdb_client() as duckdb:
        duckdb.execute("INSTALL AND LOAD postgres;")
        db_credentials = (
            f"dbname={staging_db} user={POSTGRES_USER} host={POSTGRES_HOST} "
            f"password={POSTGRES_PASSWORD} port={POSTGRES_PORT}"
        )
        duckdb.execute(f"ATTACH '{db_credentials}' AS db (TYPE postgres)")

        for table, path in TABLES_AND_PATHS.items():
            log_insert_start(table=table, path=path)
            parquet_path = f"s3://{silver_bucket}/{path}"
            duckdb.execute(f"""
                           INSERT INTO db.public.{table} BY NAME
                           SELECT * FROM read_parquet('{parquet_path}')
                           """)

            row = duckdb.execute(f"SELECT COUNT(*) FROM db.public.{table}").fetchone()
            count = row[0] if row else 0
            total_count += count
            log_insert_done(path=path, table=table, count=count)

        historique_path = (
            f"s3://{silver_bucket}/historique/expeditions/annee=*/*.parquet"
        )

        log_insert_start(table="historique", path=historique_path)
        duckdb.execute(f"""
                    INSERT INTO db.public.historique BY NAME
                    SELECT
                        h.id, h.categorie_produit, h.date_expedition, h.poids_kg,
                        h.delai_livraison_jour, h.cout_transport_eur, h.statut, h.annee,
                        c.id AS client_id,
                        e.id AS entrepot_id
                    FROM read_parquet('{historique_path}', hive_partitioning=true) AS h
                    INNER JOIN db.public.clients AS c ON TRIM(UPPER(h.client)) = TRIM(UPPER(c.nom))
                    INNER JOIN db.public.entrepots AS e ON TRIM(UPPER(h.entrepot)) = TRIM(UPPER(e.ville));
                    """)

        h_row = duckdb.execute("SELECT COUNT(*) FROM db.public.historique").fetchone()
        h_count = h_row[0] if h_row else 0
        total_count += h_count
        log_insert_done(path=historique_path, table="historique", count=h_count)

        commandes_clients_path = (
            f"s3://{silver_bucket}/clients_commandes/commandes_clients.parquet"
        )
        log_insert_start(table="commandes_clients", path=commandes_clients_path)

        duckdb.execute(f"""
                       INSERT INTO db.public.commandes_clients BY NAME
                       SELECT
                        cc.commande_id AS ref_commande, cc.date_commande, cc.libelle, cc.quantite,
                        cc.poids_kg, cc.chaine_froid_requise,
                        e.id AS entrepot_id,
                        p.id AS produit_id,
                        c.id AS client_id
                       FROM read_parquet('{commandes_clients_path}') AS cc
                       INNER JOIN db.public.entrepots AS e ON TRIM(UPPER(cc.entrepot)) = TRIM(UPPER(e.code))
                       INNER JOIN db.public.produits AS p ON TRIM(UPPER(p.sku)) = TRIM(UPPER(cc.sku))
                       INNER JOIN db.public.clients AS c ON TRIM(UPPER(c.code)) = TRIM(UPPER(cc.client_code))
                       """)

        cc_row = duckdb.execute(
            "SELECT COUNT(*) FROM db.public.commandes_clients"
        ).fetchone()
        cc_count = cc_row[0] if cc_row else 0
        total_count += cc_count
        log_insert_done(
            path=commandes_clients_path, table="commandes_clients", count=cc_count
        )

        duration = time.perf_counter() - start
        logger.info(
            "Staging successfully done : %s rows inserted in %.2f seconds",
            total_count,
            duration,
        )
        
        return total_count


if __name__ == "__main__":
    setup_logging()
    loading_staging()
