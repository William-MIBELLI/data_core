import logging

from src.config import BRONZE_BUCKET, SILVER_BUCKET
from src.utils.duckdb_client import get_duckdb_client
from src.utils.logger import setup_logging
from src.utils.s3_client import ensure_bucket_exist, get_client

logger = logging.getLogger(__name__)

FLUXPRO_TABLES = [
    "clients",
    "commandes",
    "entrepots",
    "expeditions",
    "lignes_commande",
    "produits",
    "stocks",
]


def transform_fluxpro(
    ingestion_date: str | None = None,
    silver_bucket: str = SILVER_BUCKET,
    bronze_bucket: str = BRONZE_BUCKET,
):
    """Récupère les données bronzes de FluxPro et les insère en Parquet dans silver"""
    logger.info("Starting transform FluxPro")

    s3_client = get_client()
    ensure_bucket_exist(bucket_name=silver_bucket, client=s3_client, retention_day=None)

    run_date = ingestion_date or "*"
    date_filter = (
        "" if ingestion_date else "QUALIFY ingestion_date = MAX(ingestion_date) OVER ()"
    )

    with get_duckdb_client() as con:
        for table in FLUXPRO_TABLES:
            source_path = f"s3://{bronze_bucket}/fluxpro/{table}/ingestion_date={run_date}/{table}.csv"
            temp_table_name = f"raw_{table}"
            con.execute(f"""
                        CREATE OR REPLACE TEMP TABLE {temp_table_name} AS
                        SELECT * 
                        FROM read_csv_auto('{source_path}', hive_partitioning=true)
                        {date_filter}
                        """)

            row = con.execute(f"SELECT COUNT(*) FROM {temp_table_name}").fetchone()
            raw_count = row[0] if row else 0

            silver_table_name = f"silver_{table}"
            target_path = f"s3://{silver_bucket}/fluxpro/{table}.parquet"

            con.execute(f"""
                        CREATE OR REPLACE TEMP TABLE {silver_table_name} AS
                        SELECT DISTINCT *
                        EXCLUDE ingestion_date
                        FROM {temp_table_name}
                        WHERE id IS NOT NULL
                        """)

            clean_row = con.execute(
                f"SELECT COUNT(*) FROM {silver_table_name}"
            ).fetchone()
            clean_count = clean_row[0] if clean_row else 0

            logger.info(
                "%s cleaned: %d raw rows -> %d clean rows (%d dropped)",
                table,
                raw_count,
                clean_count,
                raw_count - clean_count,
            )

            con.execute(
                f"COPY {silver_table_name} TO '{target_path}' (FORMAT PARQUET)"
            )

    logger.info(
        f"Transform FluxPro successfully done, {len(FLUXPRO_TABLES)} tables transformed"
    )

    return len(FLUXPRO_TABLES)


if __name__ == "__main__":
    setup_logging()
    transform_fluxpro()
