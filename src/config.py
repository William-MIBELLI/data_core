import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BRONZE_BUCKET = os.environ.get("S3_BUCKET_BRONZE") or "bronze"
SILVER_BUCKET = os.environ.get("S3_BUCKET_SILVER", "silver") 
S3_ENDPOINT = os.environ.get("S3_ENDPOINT_URL","")
S3_ACCESS_KEY = os.environ.get("S3_ACCESS_KEY")
S3_SECRET_KEY = os.environ.get("S3_SECRET_KEY")

BASE_DIR = Path(__file__).resolve().parent.parent
FIXTURES_DIR = BASE_DIR / "fixtures"

POSTGRES_USER = os.environ.get("POSTGRES_USER")
POSTGRES_PASSWORD = os.environ.get("POSTGRES_PASSWORD")
POSTGRES_DB = os.environ.get("POSTGRES_DB")
POSTGRES_PORT = os.environ.get("POSTGRES_PORT")
POSTGRES_HOST = os.environ.get("POSTGRES_HOST")
FLUXPRO_DB = "fluxpro_source"


TRANSFLOW_BASE_URL = os.environ.get(
    "TRANSFLOW_API_URL", "http://localhost:5050"
).rstrip("/")
TRANSFLOW_API_ENDPOINT = f"{TRANSFLOW_BASE_URL}/api"
TRANSFLOW_API_KEY = os.environ.get("TRANSFLOW_API_KEY", "")
TRANSFLOW_PORTAL_ENDPOINT = f"{TRANSFLOW_BASE_URL}/portail-transporteur/colis"

STAGING_DB = os.environ.get('STAGING_DB', 'staging_db')
