from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

import boto3
from botocore.exceptions import ClientError

from src.config import (
    S3_ACCESS_KEY,
    S3_ENDPOINT,
    S3_SECRET_KEY,
)

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

logger = logging.getLogger(__name__)


def get_client() -> S3Client:
    """Crée le client S3 et le return"""
    s3 = boto3.client(
        "s3",
        endpoint_url=S3_ENDPOINT,
        aws_access_key_id=S3_ACCESS_KEY,
        aws_secret_access_key=S3_SECRET_KEY,
        region_name="us-east-1",
    )
    return s3


def ensure_bucket_exist(
    bucket_name: str, client: S3Client, retention_day: int | None = 30
):
    """Vérifie si le bucket existe, sinon le crée"""
    logger.debug(f"Checking if bucket {bucket_name} exist")
    response = client.list_buckets()
    for bucket in response["Buckets"]:
        if bucket.get("Name") == bucket_name:
            logger.debug("Bucket found")
            return
    logger.info("Bucket not found")
    create_bucket(bucket_name=bucket_name, client=client, retention_day=retention_day)


def create_bucket(bucket_name: str, client: S3Client, retention_day: int | None = 30):
    """Crée le bucket et lui ajoute une règle de retention"""
    logger.info(f"Creating bucket {bucket_name}")
    try:
        client.create_bucket(Bucket=bucket_name)
        if retention_day is not None:
            set_bucket_retention(bucket_name=bucket_name, client=client, days=retention_day)
    except ClientError as e:
        logger.error(e)
        raise


def set_bucket_retention(bucket_name: str, client: S3Client, days: int = 30) -> None:
    """Ajoute une règle de rétention au bucket"""
    logger.info(f"Creating retention rule for {bucket_name}")
    client.put_bucket_lifecycle_configuration(
        Bucket=bucket_name,
        LifecycleConfiguration={
            "Rules": [
                {
                    "ID": f"expire-after-{days}-days",
                    "Status": "Enabled",
                    "Expiration": {"Days": days},
                    "Filter": {"Prefix": ""},
                }
            ]
        },
    )


def upload_file(client: S3Client, path: Path, bucket_name: str, storage_name: str):
    """Charge le fichier dans le bucket"""
    logger.info(f"Uploading {path} -> {storage_name}")
    with open(path, "rb") as f:
        client.upload_fileobj(f, bucket_name, storage_name)


def upload_bytes(
    client: S3Client,
    bucket_name: str,
    storage_key: str,
    data: bytes,
    content_type: str = "application/octet-stream",
) -> None:
    """Charge les données binaires dans le bucket"""
    logger.info(f"Uploading {storage_key} -> {bucket_name}")
    client.put_object(
        Bucket=bucket_name, Key=storage_key, Body=data, ContentType=content_type
    )
