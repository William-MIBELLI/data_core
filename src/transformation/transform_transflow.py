import logging

from duckdb import DuckDBPyConnection

from src.config import BRONZE_BUCKET, SILVER_BUCKET
from src.utils.duckdb_client import get_duckdb_client
from src.utils.logger import setup_logging
from src.utils.s3_client import ensure_bucket_exist, get_client

logger = logging.getLogger(__name__)


def transform_transporteurs(
    con: DuckDBPyConnection,
    run_date: str,
    filter_date: str,
    bronze_bucket: str,
    silver_bucket: str,
):
    logger.info("Transforming Transporteurs")
    source_path = f"s3://{bronze_bucket}/transflow/transporteurs/ingestion_date={run_date}/transporteurs.json"

    con.execute(f"""
                CREATE OR REPLACE TEMP TABLE raw_transporteurs AS
                SELECT * FROM
                read_json_auto('{source_path}', hive_partitioning=true)
                {filter_date}
                """)

    row = con.execute("SELECT COUNT(*) FROM raw_transporteurs").fetchone()
    raw_count = row[0] if row else 0

    con.execute("""
                CREATE OR REPLACE TEMP TABLE silver_transporteurs AS
                SELECT DISTINCT
                    CAST(id AS INTEGER) AS id,
                    sha256(LOWER(TRIM(contact))) AS contact_hash,
                    TRIM(nom) AS nom
                FROM raw_transporteurs
                WHERE id IS NOT NULL
                """)

    clean_row = con.execute("SELECT COUNT(*) FROM silver_transporteurs").fetchone()
    clean_count = clean_row[0] if clean_row else 0

    logger.info(
        "transporteurs cleaned: %d raw rows -> %d clean rows (%d dropped)",
        raw_count,
        clean_count,
        raw_count - clean_count,
    )

    target_path = f"s3://{silver_bucket}/transflow/transporteurs.parquet"
    con.execute(f"COPY silver_transporteurs TO '{target_path}' (FORMAT PARQUET)")

    return int(clean_count)


def transform_tournees(
    con: DuckDBPyConnection,
    run_date: str,
    filter_date: str,
    bronze_bucket: str,
    silver_bucket: str,
):
    logger.info("Transforming tournees")

    source_path = f"s3://{bronze_bucket}/transflow/tournees/ingestion_date={run_date}/tournees.json"

    con.execute(f"""
                CREATE OR REPLACE TEMP TABLE raw_tournees AS
                SELECT * FROM
                read_json_auto('{source_path}', hive_partitioning=true)
                {filter_date}
                """)

    row = con.execute("SELECT COUNT(*) FROM raw_tournees").fetchone()
    raw_count = row[0] if row else 0

    con.execute("""
                CREATE OR REPLACE TEMP TABLE silver_tournees AS
                SELECT DISTINCT
                    CAST(id AS INTEGER) AS id,
                    CAST(transporteur_id AS INTEGER) AS transporteur_id,
                    UPPER(TRIM(vehicule_id)) AS vehicule_id,
                    sha256(LOWER(TRIM(chauffeur))) AS chauffeur_hash,
                    CAST(date AS DATE) AS date_tournee
                FROM raw_tournees
                WHERE id IS NOT NULL
                AND date_tournee IS NOT NULL
                """)

    clean_row = con.execute("SELECT COUNT(*) FROM silver_tournees").fetchone()
    clean_count = clean_row[0] if clean_row else 0

    logger.info(
        "Tournees cleaned: %d raw rows -> %d clean rows (%d dropped)",
        raw_count,
        clean_count,
        raw_count - clean_count,
    )
    target_path = f"s3://{silver_bucket}/transflow/tournees.parquet"
    con.execute(f"COPY silver_tournees TO '{target_path}' (FORMAT PARQUET)")

    return int(clean_count)


def transform_livraisons(
    con: DuckDBPyConnection,
    run_date: str,
    filter_date: str,
    bronze_bucket: str,
    silver_bucket: str,
):
    source_api_path = f"s3://{bronze_bucket}/transflow/livraisons/ingestion_date={run_date}/livraisons.json"
    source_scraped_path = f"s3://{bronze_bucket}/transflow/scraping/ingestion_date={run_date}/livraisons.json"

    con.execute(f"""
                CREATE OR REPLACE TEMP TABLE raw_api_livraisons AS
                SELECT * FROM
                read_json_auto('{source_api_path}', hive_partitioning=true)
                {filter_date}
                """)

    con.execute(f"""
                 CREATE OR REPLACE TEMP TABLE raw_scrap_livraisons AS
                 SELECT * FROM
                 read_json_auto('{source_scraped_path}', hive_partitioning=true)
                 {filter_date}
                 """)

    api_row = con.execute("SELECT COUNT(*) FROM raw_api_livraisons").fetchone()
    raw_api_count = api_row[0] if api_row else 0

    scrap_row = con.execute("SELECT COUNT(*) FROM raw_scrap_livraisons").fetchone()
    raw_scrap_count = scrap_row[0] if scrap_row else 0

    con.execute("""
                CREATE OR REPLACE TEMP TABLE silver_api_livraisons AS
                SELECT DISTINCT
                    CAST(id as INTEGER) AS id,
                    CAST(tournee_id AS INTEGER) AS tournee_id,
                    TRIM(statut) AS statut,
                    TRIM(tracking_number) AS tracking_number,
                    TRY_CAST(heure_estimee AS TIME) AS heure_estimee,
                    TRY_CAST(heure_reelle AS TIME) AS heure_reelle,
                    TRIM(UPPER(split_part(adresse_livraison,',',-1))) AS ville_livraison,
                    'api' AS source
                FROM raw_api_livraisons
                WHERE id IS NOT NULL
                AND heure_estimee IS NOT NULL
                """)

    con.execute("""
                CREATE OR REPLACE TEMP TABLE silver_scrap_livraisons AS
                SELECT DISTINCT
                    CAST(Tournee AS INTEGER) AS tournee_id,
                    TRIM(Statut) AS statut,
                    TRIM(tracking_number) AS tracking_number,
                    TRIM(UPPER(split_part("Adresse de livraison", ',', -1))) AS ville_livraison,
                    TRY_CAST("Heure estimee" AS TIME) AS heure_estimee,
                    TRY_CAST(NULLIF(TRIM("Heure reelle"), '-') AS TIME) AS heure_reelle,
                    'scraping' AS source
                FROM raw_scrap_livraisons
                WHERE tracking_number IS NOT NULL
                """)

    clean_api_row = con.execute("SELECT COUNT(*) FROM silver_api_livraisons").fetchone()
    clean_api_count = clean_api_row[0] if clean_api_row else 0

    logger.info(
        "livraisons API cleaned: %d raw rows -> %d clean rows (%d dropped)",
        raw_api_count,
        clean_api_count,
        raw_api_count - clean_api_count,
    )

    clean_scrap_row = con.execute(
        "SELECT COUNT(*) FROM silver_scrap_livraisons"
    ).fetchone()
    clean_scrap_count = clean_scrap_row[0] if clean_scrap_row else 0

    logger.info(
        "livraisons Scraping cleaned: %d raw rows -> %d clean rows (%d dropped)",
        raw_scrap_count,
        clean_scrap_count,
        raw_scrap_count - clean_scrap_count,
    )

    con.execute("""
                CREATE OR REPLACE TEMP TABLE silver_merged_livraisons AS
                WITH merged AS (
                    SELECT * FROM silver_api_livraisons
                    UNION ALL BY NAME
                    SELECT * FROM silver_scrap_livraisons
                )
                SELECT * 
                FROM merged
                QUALIFY ROW_NUMBER() OVER(
                    PARTITION BY tracking_number
                    ORDER BY CASE WHEN source = 'api' THEN 1 ELSE 2 END
                ) = 1
                """)

    merged_row = con.execute("SELECT COUNT(*) FROM silver_merged_livraisons").fetchone()
    merged_count = merged_row[0] if merged_row else 0

    logger.info(
        "Merged livraisons: %d raw rows -> %d clean rows (%d dropped)",
        clean_scrap_count + clean_api_count,
        merged_count,
        (clean_api_count + clean_scrap_count) - merged_count,
    )

    target_path = f"s3://{silver_bucket}/transflow/livraisons.parquet"
    con.execute(f"COPY silver_merged_livraisons TO '{target_path}' (FORMAT PARQUET)")

    return int(merged_count)


def transform_transflow(
    ingestion_date: str | None = None,
    silver_bucket: str = SILVER_BUCKET,
    bronze_bucket: str = BRONZE_BUCKET,
):
    """Nettoie Transflow et l'insère en Parquet depuis Bronze vers Silver"""
    logger.info("Starting Transform Transflow")

    s3_client = get_client()
    ensure_bucket_exist(bucket_name=silver_bucket, client=s3_client, retention_day=None)

    run_date = ingestion_date or "*"
    filter_date = (
        "" if ingestion_date else "QUALIFY ingestion_date = MAX(ingestion_date) OVER ()"
    )
    total_clean_count = 0
    with get_duckdb_client() as con:
        total_clean_count += transform_transporteurs(
            con=con,
            run_date=run_date,
            filter_date=filter_date,
            bronze_bucket=bronze_bucket,
            silver_bucket=silver_bucket,
        )
        total_clean_count += transform_tournees(
            con=con,
            silver_bucket=silver_bucket,
            bronze_bucket=bronze_bucket,
            filter_date=filter_date,
            run_date=run_date,
        )
        total_clean_count += transform_livraisons(
            con=con,
            silver_bucket=silver_bucket,
            bronze_bucket=bronze_bucket,
            filter_date=filter_date,
            run_date=run_date,
        )

    logger.info(f"TransFlow transform successfully done, {total_clean_count}")

    return total_clean_count


if __name__ == "__main__":
    setup_logging()
    transform_transflow()
