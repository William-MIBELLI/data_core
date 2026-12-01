import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BRONZE_BUCKET = os.environ.get('S3_BUCKET_BRONZE') or "bronze"
S3_ENDPOINT = os.environ.get('S3_ENDPOINT_URL')
S3_ACCESS_KEY = os.environ.get('S3_ACCESS_KEY')
S3_SECRET_KEY = os.environ.get('S3_SECRET_KEY')

BASE_DIR = Path(__file__).resolve().parent.parent
FIXTURES_DIR = BASE_DIR / "fixtures"
