import json
import logging
from datetime import datetime

import requests
from requests import Session

from src.config import BRONZE_BUCKET, TRANSFLOW_API_ENDPOINT, TRANSFLOW_API_KEY
from src.utils.logger import setup_logging
from src.utils.s3_client import ensure_bucket_exist, get_client, upload_bytes

logger = logging.getLogger(__name__)
RESOURCES = ("transporteurs", "livraisons", "tournees")


def fetch_resource(ressource: str, session: Session):
    """Télécharge les données depuis l'API Transflow, gère la pagination automatiquement"""
    logger.info(f"Starting fetch {ressource}")
    api_endpoint = f"{TRANSFLOW_API_ENDPOINT.rstrip('/')}/{ressource}"
    data = []
    current_page = 1

    while True:
        params = {"page": current_page, "per_page": 200}
        response = session.get(url=api_endpoint, params=params, timeout=10)
        response.raise_for_status()
        payload = response.json()

        if isinstance(payload, list):
            data.extend(payload)
            break

        data.extend(payload["results"])

        if payload["page"] >= payload["total_pages"]:
            break

        current_page += 1

    return data


def build_s3_key(resource_name: str, run_date: str):
    """Construit la key dans le bucket S3"""
    return f"transflow/{resource_name}/ingestion_date={run_date}/{resource_name}.json"


def extract_transflow_api(
    bucket_name: str = BRONZE_BUCKET,
    ingestion_date: str | None = None,
    api_key: str = TRANSFLOW_API_KEY,
):
    """Télécharge les données depuis l'API et les insère dans le bucket"""
    logger.info("Starting Transflow API extraction")
    if not api_key:
        raise ValueError("Transflow API KEY is missing")

    run_date = ingestion_date or datetime.now().strftime("%Y-%m-%d")

    s3_client = get_client()
    ensure_bucket_exist(client=s3_client, bucket_name=bucket_name)

    total_data_uploaded = 0
    with requests.Session() as session:
        session.headers.update({"X-API-Key": api_key})
        for r in RESOURCES:
            data = fetch_resource(ressource=r, session=session)
            s3_key = build_s3_key(resource_name=r, run_date=run_date)
            upload_bytes(
                client=s3_client,
                bucket_name=bucket_name,
                content_type="application/json",
                data=json.dumps(data, ensure_ascii=False).encode("utf-8"),
                storage_key=s3_key,
            )
            logger.debug(f"{r} uploaded : {len(data)}")
            total_data_uploaded += len(data)

    logger.info(f"Transflow API extraction successfully done, {total_data_uploaded} data uploaded")
    return total_data_uploaded


if __name__ == "__main__":
    setup_logging()
    extract_transflow_api()
