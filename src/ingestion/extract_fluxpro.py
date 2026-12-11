import io
import logging
from datetime import datetime

from psycopg import Connection, sql

from src.config import BRONZE_BUCKET, FLUXPRO_DB
from src.utils.db_client import get_connection
from src.utils.logger import setup_logging
from src.utils.s3_client import ensure_bucket_exist, get_client, upload_bytes

logger = logging.getLogger(__name__)


def get_tables(conn: Connection) -> list[str]:
    """Récupère toutes les tables dans le schema public de FluxPro"""

    logger.info("Get tables from fluxpro_source.public")

    with conn.cursor() as cur:
        cur.execute("""
                  SELECT table_name
                  from information_schema.tables
                  WHERE table_schema = 'public'
                  AND table_type = 'BASE TABLE'
                  ORDER BY table_name
                  """)
        tables = [row[0] for row in cur.fetchall()]

        if len(tables) == 0:
            logger.warning("No tables found.")
            return []

        logger.info(f"Found {len(tables)} tables")
        return tables


def fetch_data_from_tables(conn: Connection, table: str) -> bytes:
    """Fetch les données de la table vers STDOUT"""
    buffer = io.BytesIO()
    logger.info(f"Fetch data bytes from {table}")
    with conn.cursor() as cur:
        try:
            query = sql.SQL("COPY {table} TO STDOUT WITH (FORMAT CSV, HEADER)").format(
                table=sql.Identifier(table)
            )
            with cur.copy(query) as copy:
                for data in copy:
                    buffer.write(data)
            return buffer.getvalue()
        except Exception:
            logger.exception("Extraction failed for table %s", table)
            raise


def build_s3_fluxpro_key(table_name: str, run_date: str) -> str:
    """Construit la key HIVE pour la table dans le bucket bronze"""
    return f"fluxpro/{table_name}/ingestion_date={run_date}/{table_name}.csv"


def extract_fluxpro_db(
    ingestion_date: str | None = None,
    bucket_name: str = BRONZE_BUCKET,
    db_name: str = FLUXPRO_DB,
):
    """Fonction principale d'extraction des données de la base de donnée FluxPro"""
    
    logger.info("Starting fluxpro db extraction")
    with get_connection(db_name=db_name) as conn:
        tables = get_tables(conn=conn)
        
        if not tables:
          return 0
        
        s3_client = get_client()
        ensure_bucket_exist(bucket_name=bucket_name, client=s3_client)
        run_date = ingestion_date or datetime.now().strftime("%Y-%m-%d")

        uploaded_tables = 0
        for table in tables:
            table_data = fetch_data_from_tables(conn=conn, table=table)
            storage_key = build_s3_fluxpro_key(table_name=table, run_date=run_date)
            upload_bytes(
                bucket_name=bucket_name,
                client=s3_client,
                data=table_data,
                storage_key=storage_key,
                content_type="text/csv"
            )
            logger.debug(f"{table} processing done")
            uploaded_tables += 1

    logger.info(f"Fluxpro extraction successfully done, {uploaded_tables} tables extracted")
    return uploaded_tables


if __name__ == "__main__":
    setup_logging()
    extract_fluxpro_db()
