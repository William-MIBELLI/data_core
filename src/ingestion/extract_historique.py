import logging
from datetime import datetime
from pathlib import Path

from src.config import BRONZE_BUCKET, FIXTURES_DIR
from src.utils.logger import setup_logging
from src.utils.s3_client import ensure_bucket_exist, get_client, upload_file

logger = logging.getLogger(__name__)


def build_s3_key(run_date: str) -> str:
    return f"historique/expeditions/ingestion_date={run_date}/omega_historique_expeditions.csv"

def extract_historique(
    source_dir: Path = FIXTURES_DIR / "historique",
    ingestion_date: str | None = None,
    bucket_name: str = BRONZE_BUCKET,
) -> int:
    """Récupère le fichier CSV d'historique des expéditions et l'ajoute dans le bucket bronze"""
    
    logger.info("Starting historical extraction")
    
    if not source_dir.exists():
        raise FileNotFoundError(f"Source dir not found : {source_dir}")
    
    file_path = source_dir / "omega_historique_expeditions.csv"
    
    if not file_path.exists():
        raise FileNotFoundError(f"File not found : {file_path}")
    
    client = get_client()
    ensure_bucket_exist(client=client, bucket_name=bucket_name)
    
    run_date = ingestion_date or datetime.now().strftime("%Y-%m-%d")
    
    s3_key = build_s3_key(run_date=run_date)
    upload_file(
        client=client,
        path=file_path,
        storage_name=s3_key,
        bucket_name=bucket_name
    )
    logger.info("Upload successfully done")
    return 1


if __name__ == "__main__":
    setup_logging()
    extract_historique()
