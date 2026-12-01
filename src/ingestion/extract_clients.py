import logging
from datetime import datetime
from pathlib import Path

from src.config import BRONZE_BUCKET, FIXTURES_DIR
from src.utils.s3_client import ensure_bucket_exist, get_client, upload_file

logger = logging.getLogger(__name__)


def build_s3_key(file_name: str, ingestion_date: str) -> str:
    """Crée la clé de partitionnement HIVE pour le fichier"""
    client_name = file_name.split("_")[0]
    return f"clients/{client_name}/ingestion_date={ingestion_date}/{file_name}.csv"


def extract_clients(
    ingestion_date: str | None = None,
    bucket_name: str = BRONZE_BUCKET,
    source_dir: Path = FIXTURES_DIR / "clients_fichiers",
):
    """Extrait les fichiers CSV du dossier fixtures/clients_fichiers"""
    
    if not source_dir.exists():
        raise FileNotFoundError(f"Source directory not found :  {source_dir}")
    
    run_date = ingestion_date or datetime.now().strftime("%Y-%m-%d")
    
    s3_client = get_client()
    ensure_bucket_exist(bucket_name=bucket_name, client=s3_client)

    csv_files = sorted(source_dir.glob("*.csv"))
    uploaded_file_number = 0
    
    if not csv_files:
        logger.warning("No CSV files found in %s", source_dir)
        return uploaded_file_number

    for file in csv_files:
        storage_name = build_s3_key(file_name=file.stem, ingestion_date=run_date)

        upload_file(
            client=s3_client,
            bucket_name=bucket_name,
            storage_name=storage_name,
            path=file,
        )

        logger.info(f"Uploaded : {file.name} -> {bucket_name}")
        uploaded_file_number += 1

    logger.info(f"{uploaded_file_number}/{len(csv_files)} files uploaded ")
    
    return uploaded_file_number


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
    )
    extract_clients()
