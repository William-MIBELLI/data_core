import json
import logging
import random
from datetime import datetime

import requests
from bs4 import BeautifulSoup
from requests import RequestException, Session

from src.config import BRONZE_BUCKET, TRANSFLOW_PORTAL_ENDPOINT
from src.utils.logger import setup_logging
from src.utils.s3_client import ensure_bucket_exist, get_client, upload_bytes

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14.5; rv:126.0) Gecko/20100101 Firefox/126.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:126.0) Gecko/20100101 Firefox/126.0",
]

logger = logging.getLogger(__name__)


def build_s3_key(run_date: str):
    return f"transflow/scraping/ingestion_date={run_date}/livraisons.json"


def build_headers():
    """Fournit un user agent aléatoire pour améliorer la résilience du script face au détecteur de bots"""
    user_agent = random.choice(USER_AGENTS)
    headers = {"user-agent": user_agent}
    return headers


def scrap_details(livraison_id: str, session: Session):
    """Navigue jusqu'à la page de détails de la livraison et return un objet serializable"""
    logger.debug(f"Starting scrap for {livraison_id}")
    endpoint = f"{TRANSFLOW_PORTAL_ENDPOINT.rstrip('/')}/{livraison_id}"
    headers = build_headers()
    try:
        response = session.get(url=endpoint, timeout=10, headers=headers)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        livraison = {"tracking_number": livraison_id}
        for row in soup.find_all("tr"):
            th = row.find("th")
            td = row.find("td")
            if th and td:
                livraison[th.get_text(strip=True)] = td.get_text(strip=True)

        return livraison

    except RequestException as e:
        logger.warning(f"Failed to load data for livraison {livraison_id} : {e}")
        return


def scrap_transflow(
    ingestion_date: str | None = None,
    bucket_name: str = BRONZE_BUCKET,
):
    logger.info("Starting Transflow Portal scrap")

    s3_client = get_client()
    ensure_bucket_exist(bucket_name=bucket_name, client=s3_client)
    data = []
    run_date = ingestion_date or datetime.now().strftime("%Y-%m-%d")
    headers = build_headers()

    with requests.Session() as session:
        try:
            response = session.get(
                url=TRANSFLOW_PORTAL_ENDPOINT, timeout=10, headers=headers
            )
            response.raise_for_status()
        except RequestException as e:
            logger.error(f"Unable to access portal : {e}")
            raise

        soup = BeautifulSoup(response.text, "html.parser")

        for link in soup.find_all("a", href=True):
            if not str(link["href"]).startswith("/portail-transporteur/colis/"):
                continue

            livraison_id = str(link["href"]).split("/")[-1]
            livraison = scrap_details(livraison_id=livraison_id, session=session)

            if livraison:
                data.append(livraison)

    s3_key = build_s3_key(run_date=run_date)

    if not data:
        logger.warning("No data found for extraction")
        return 0

    upload_bytes(
        bucket_name=bucket_name,
        client=s3_client,
        content_type="application/json",
        data=json.dumps(data, ensure_ascii=False).encode("utf-8"),
        storage_key=s3_key,
    )

    logger.info(f"Scrap successfully done. {len(data)} deliveries scrapped in 1 file")
    return len(data)


if __name__ == "__main__":
    setup_logging()
    scrap_transflow()
