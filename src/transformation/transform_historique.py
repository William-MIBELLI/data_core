import logging

from src.config import BRONZE_BUCKET, SILVER_BUCKET
from src.utils.duckdb_client import get_duckdb_client
from src.utils.logger import setup_logging
from src.utils.s3_client import ensure_bucket_exist, get_client

logger = logging.getLogger(__name__)


def transform_historique(
    ingestion_date: str | None = None,
    bronze_bucket: str = BRONZE_BUCKET,
    silver_bucket: str = SILVER_BUCKET,
):
    """Nettoie l'historique OMEGA dans bronze et l'insère en Parquet dans Silver partionné par année"""
    
    logger.info("Starting historique transformation (Bronze -> Silver)")
    s3_client = get_client()
    ensure_bucket_exist(
        bucket_name=silver_bucket, retention_day=None, client=s3_client
    )

    source_date = "*" if not ingestion_date else ingestion_date
    date_filter = (
        ""
        if ingestion_date
        else "QUALIFY ingestion_date = MAX(ingestion_date) OVER ()"
    )

    source_path = (
        f"s3://{bronze_bucket}/historique/expeditions/"
        f"ingestion_date={source_date}/omega_historique_expeditions.csv"
    )

    target_path = f"s3://{silver_bucket}/historique/expeditions"

    with get_duckdb_client() as con:
        con.execute(f"""
                    CREATE OR REPLACE TEMP TABLE raw_historique AS
                    SELECT * 
                    FROM read_csv_auto('{source_path}', hive_partitioning=true)
                    {date_filter}
                    """)

        row = con.execute("SELECT COUNT(*) FROM raw_historique").fetchone()
        raw_count = row[0] if row else 0

        con.execute("""
            CREATE OR REPLACE TEMP TABLE silver_historique AS
            SELECT DISTINCT
                CAST(id AS INTEGER) AS id,
                TRIM(client) AS client,
                TRIM(entrepot) AS entrepot,
                TRIM(categorie_produit) AS categorie_produit,
                CAST(date_expedition AS DATE) AS date_expedition,
                CAST(poids_kg AS DOUBLE) AS poids_kg,
                CAST(delai_livraison_jour AS INTEGER) AS delai_livraison_jour,
                CAST(cout_transport_eur AS DOUBLE) AS cout_transport_eur,
                TRIM(statut) AS statut,
                EXTRACT(YEAR FROM CAST(date_expedition AS DATE))::INTEGER AS annee
            FROM raw_historique
            WHERE id IS NOT NULL
              AND date_expedition IS NOT NULL
              AND poids_kg > 0
              AND cout_transport_eur >= 0
        """)

        clean_row = con.execute("SELECT COUNT(*) FROM silver_historique").fetchone()
        clean_count = clean_row[0] if clean_row else 0
        
        logger.info(
            "Historique cleaned: %d raw rows -> %d clean rows (%d dropped)",
            raw_count,
            clean_count,
            raw_count - clean_count,
        )

        con.execute(f"""
                    COPY silver_historique
                    TO '{target_path}'
                    (FORMAT PARQUET, PARTITION_BY (annee), OVERWRITE_OR_IGNORE)
                    """)

        logger.info("Historique written to %s (Parquet partitioned by annee)", target_path)
        return clean_count


if __name__ == "__main__":
    setup_logging()
    transform_historique()
