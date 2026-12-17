import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BRONZE_BUCKET = os.environ.get("S3_BUCKET_BRONZE") or "bronze"
SILVER_BUCKET = os.environ.get("S3_BUCKET_SILVER", "silver")
S3_ENDPOINT = os.environ.get("S3_ENDPOINT_URL", "")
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

STAGING_DB = os.environ.get("STAGING_DB", "staging_db")


JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "change_me")
JWT_ALGORITHM = os.environ.get("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_MINUTES = os.environ.get("JWT_EXPIRE_MINUTES", "30")

API_PASSWORD_ADMIN = os.environ.get("API_PASSWORD_ADMIN", "admin_pass")
API_PASSWORD_ANALYSTE = os.environ.get("API_PASSWORD_ANALYSTE", "analyste_pass")
API_PASSWORD_BI = os.environ.get("API_PASSWORD_BI", "bi_pass")


DWH_DB = os.environ.get("DWH_DB", "omega_bi")