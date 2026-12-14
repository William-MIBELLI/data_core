import logging

from duckdb import DuckDBPyConnection

from src.config import BRONZE_BUCKET, SILVER_BUCKET
from src.utils.duckdb_client import get_duckdb_client
from src.utils.logger import setup_logging
from src.utils.s3_client import ensure_bucket_exist, get_client

logger = logging.getLogger(__name__)

def merge_clients(silver_bucket: str, con: DuckDBPyConnection):
    logger.info("Merging clients")
    
    target_path = f"s3://{silver_bucket}/clients_commandes/commandes_clients.parquet"
    
    con.execute("""
                CREATE OR REPLACE TEMP TABLE silver_merged_clients AS
                WITH merged AS (
                    SELECT * FROM silver_norddrive
                    UNION ALL BY NAME
                    SELECT * FROM silver_freshmarket
                    UNION ALL BY NAME
                    SELECT * FROM silver_mediotex
                )
                SELECT * FROM merged
                """)
    
    row = con.execute("SELECT COUNT(*) FROM silver_merged_clients").fetchone()
    count = row[0] if row else 0
    
    con.execute(f"COPY silver_merged_clients TO '{target_path}' (FORMAT PARQUET)")
    
    return count
    

def transform_norddrive(
    run_date: str,
    bronze_bucket: str,
    filter_date: str,
    con: DuckDBPyConnection,
) -> int:
    source_path = f"s3://{bronze_bucket}/clients/norddrive/ingestion_date={run_date}/norddrive_commandes.csv"

    logger.info('NordDrive transformation')
    con.execute(f"""
                CREATE OR REPLACE TEMP TABLE raw_norddrive AS
                SELECT * FROM
                read_csv_auto('{source_path}', hive_partitioning=true)
                {filter_date}
                """)

    row = con.execute("SELECT COUNT(*) FROM raw_norddrive").fetchone()
    raw_count = row[0] if row else 0

    con.execute("""
                CREATE OR REPLACE TEMP TABLE silver_norddrive AS
                SELECT DISTINCT
                    TRIM(ref_commande) AS commande_id,
                    CAST(try_strptime(TRIM(date_cde), ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y']) AS DATE) AS date_commande,
                    TRIM(reference_piece) AS sku,
                    TRIM(designation) AS libelle,
                    CAST(qte AS INTEGER) AS quantite,
                    ROUND(CAST(poids_unitaire_g AS DOUBLE) / 1000.0, 3) AS poids_kg,
                    TRIM(entrepot) AS entrepot,
                    'NORDDRIVE' as client_code
                FROM raw_norddrive
                WHERE ref_commande IS NOT NULL
                AND qte IS NOT NULL
                AND qte > 0
                AND date_commande IS NOT NULL
                """)

    clean_row = con.execute("SELECT COUNT(*) FROM silver_norddrive").fetchone()
    clean_count = clean_row[0] if clean_row else 0

    logger.info(
        "NordDrive cleaned: %d raw rows -> %d clean rows (%d dropped)",
        raw_count,
        clean_count,
        raw_count - clean_count,
    )
    return clean_count


def transform_freshmarket(
    run_date: str,
    bronze_bucket: str,
    filter_date: str,
    con: DuckDBPyConnection,
) -> int:
    source_path = f"s3://{bronze_bucket}/clients/freshmarket/ingestion_date={run_date}/freshmarket_commandes.csv"
    logger.info('FreshMarket transformation')
    
    con.execute(f"""
                CREATE OR REPLACE TEMP TABLE  raw_freshmarket AS
                SELECT * FROM
                read_csv_auto('{source_path}', hive_partitioning=true)
                {filter_date}
                """)

    row = con.execute("SELECT COUNT(*) FROM raw_freshmarket").fetchone()
    raw_count = row[0] if row else 0

    con.execute("""
                CREATE OR REPLACE TEMP TABLE silver_freshmarket AS
                SELECT DISTINCT
                    TRIM(id_commande_client) AS commande_id,
                    CAST(try_strptime(TRIM(date_reception), ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y']) AS DATE) AS date_commande,
                    TRIM(code_article) AS sku,
                    TRIM(libelle_produit) AS libelle,
                    CAST(quantite_commandee AS INTEGER) AS quantite,
                    CASE
                        WHEN UPPER(TRIM(chaine_froid_requise)) = 'OUI' THEN TRUE
                        WHEN UPPER(TRIM(chaine_froid_requise)) = 'NON' THEN FALSE
                        ELSE NULL
                    END AS chaine_froid_requise,                    
                    TRIM(site_livraison) AS entrepot,
                    'FRESHMARKET' as client_code
                FROM raw_freshmarket
                WHERE id_commande_client IS NOT NULL
                AND quantite_commandee IS NOT NULL
                AND quantite_commandee > 0
                AND date_commande IS NOT NULL
                """)

    clean_row = con.execute("SELECT COUNT(*) FROM silver_freshmarket").fetchone()
    clean_count = clean_row[0] if clean_row else 0

    logger.info(
        "FreshMarket cleaned: %d raw rows -> %d clean rows (%d dropped)",
        raw_count,
        clean_count,
        raw_count - clean_count,
    )

    return clean_count


def transform_mediotex(
    run_date: str,
    bronze_bucket: str,
    filter_date: str,
    con: DuckDBPyConnection,
) -> int:
    source_path = f"s3://{bronze_bucket}/clients/mediotex/ingestion_date={run_date}/mediotex_commandes.csv"
    logger.info("Mediotex transformation")
    con.execute(f"""
                CREATE OR REPLACE TEMP TABLE raw_mediotex AS
                SELECT * FROM
                read_csv_auto('{source_path}', hive_partitioning=true)
                {filter_date}
                """)

    row = con.execute("SELECT COUNT(*) FROM raw_mediotex").fetchone()
    raw_count = row[0] if row else 0

    con.execute("""
                CREATE OR REPLACE TEMP TABLE silver_mediotex AS
                SELECT DISTINCT
                    TRIM(numero_cde) AS commande_id,
                    CAST(try_strptime(TRIM(date), ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y']) AS DATE) AS date_commande,
                    TRIM(sku) AS sku,
                    TRIM(description) AS libelle,
                    CAST(quantite AS INTEGER) AS quantite,
                    TRIM(entrepot_destination) AS entrepot,
                    'MEDIOTEX' as client_code
                FROM raw_mediotex
                WHERE numero_cde IS NOT NULL
                AND quantite IS NOT NULL
                AND quantite > 0
                AND date_commande IS NOT NULL
                """)

    clean_row = con.execute("SELECT COUNT(*) FROM silver_mediotex").fetchone()
    clean_count = clean_row[0] if clean_row else 0

    logger.info(
        "Mediotex cleaned: %d raw rows -> %d clean rows (%d dropped)",
        raw_count,
        clean_count,
        raw_count - clean_count,
    )

    return int(clean_count)


def transform_clients(
    ingestion_date: str | None = None,
    silver_bucket: str = SILVER_BUCKET,
    bronze_bucket: str = BRONZE_BUCKET,
):
    """Transforme les 3 fichiers clients et les insère dans Silver"""
    logger.info("Starting transform clients")

    s3_client = get_client()
    ensure_bucket_exist(client=s3_client, bucket_name=silver_bucket, retention_day=None)

    run_date = "*" if not ingestion_date else ingestion_date
    filter_date = "" if ingestion_date else "QUALIFY ingestion_date = MAX(ingestion_date) OVER()"

    
    with get_duckdb_client() as con:
        transform_mediotex(
            run_date=run_date,
            bronze_bucket=bronze_bucket,
            filter_date=filter_date,
            con=con,
        )
        transform_freshmarket(
            run_date=run_date,
            bronze_bucket=bronze_bucket,
            filter_date=filter_date,
            con=con,
        )
        transform_norddrive(
            run_date=run_date,
            bronze_bucket=bronze_bucket,
            filter_date=filter_date,
            con=con,
        )
        
        merged_count = merge_clients(silver_bucket=silver_bucket, con=con)
        
        logger.info(f"Clients commands transformation & merge successfully done, {merged_count}")

        return merged_count

if __name__ == "__main__":
    setup_logging()
    transform_clients()
