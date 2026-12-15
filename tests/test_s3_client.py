from pathlib import Path
from unittest.mock import MagicMock

import pytest
from botocore.exceptions import ClientError

from src.utils.s3_client import (
    create_bucket,
    ensure_bucket_exist,
    set_bucket_retention,
    upload_bytes,
    upload_file,
)


def test_ensure_bucket_exist_does_not_create_when_present():
    client = MagicMock()
    client.list_buckets.return_value = {"Buckets": [{"Name": "bronze"}]}

    ensure_bucket_exist(bucket_name="bronze", client=client)

    client.create_bucket.assert_not_called()
    client.put_bucket_lifecycle_configuration.assert_not_called()


def test_ensure_bucket_exist_creates_bucket_and_retention_when_missing():
    client = MagicMock()
    client.list_buckets.return_value = {"Buckets": []}

    ensure_bucket_exist(bucket_name="bronze", client=client)

    client.create_bucket.assert_called_once_with(Bucket="bronze")
    client.put_bucket_lifecycle_configuration.assert_called_once()


def test_ensure_bucket_exist_skips_retention_when_none():
    client = MagicMock()
    client.list_buckets.return_value = {"Buckets": []}

    ensure_bucket_exist(bucket_name="silver", client=client, retention_day=None)

    client.create_bucket.assert_called_once_with(Bucket="silver")
    client.put_bucket_lifecycle_configuration.assert_not_called()


def test_create_bucket_reraises_client_error():
    client = MagicMock()
    client.create_bucket.side_effect = ClientError(
        error_response={"Error": {"Code": "AccessDenied", "Message": "Denied"}},
        operation_name="CreateBucket",
    )

    with pytest.raises(ClientError):
        create_bucket(bucket_name="bronze", client=client)


def test_set_bucket_retention_applies_expected_days():
    client = MagicMock()

    set_bucket_retention(bucket_name="bronze", client=client, days=30)

    client.put_bucket_lifecycle_configuration.assert_called_once_with(
        Bucket="bronze",
        LifecycleConfiguration={
            "Rules": [
                {
                    "ID": "expire-after-30-days",
                    "Status": "Enabled",
                    "Expiration": {"Days": 30},
                    "Filter": {"Prefix": ""},
                }
            ]
        },
    )


def test_upload_file_streams_file_to_s3(tmp_path: Path):
    client = MagicMock()
    sample_file = tmp_path / "sample.csv"
    sample_file.write_text("col1,col2\n1,2\n", encoding="utf-8")

    upload_file(
        client=client,
        path=sample_file,
        bucket_name="bronze",
        storage_name="clients/test/sample.csv",
    )

    client.upload_fileobj.assert_called_once()
    _, bucket_arg, key_arg = client.upload_fileobj.call_args.args
    assert bucket_arg == "bronze"
    assert key_arg == "clients/test/sample.csv"


def test_upload_bytes_calls_put_object():
    client = MagicMock()

    upload_bytes(
        client=client,
        bucket_name="bronze",
        storage_key="transflow/tournees.json",
        data=b'[{"id": 1}]',
        content_type="application/json",
    )

    client.put_object.assert_called_once_with(
        Bucket="bronze",
        Key="transflow/tournees.json",
        Body=b'[{"id": 1}]',
        ContentType="application/json",
    )
