from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.ingestion.extract_clients import build_s3_key, extract_clients


def test_build_s3_key_formats_hive_partition():
    key = build_s3_key(
        file_name="freshmarket_commandes",
        ingestion_date="2026-12-11",
    )
    assert (
        key
        == "clients/freshmarket/ingestion_date=2026-12-11/freshmarket_commandes.csv"
    )


def test_extract_clients_raises_when_source_dir_missing(tmp_path: Path):
    missing_dir = tmp_path / "does_not_exist"

    with pytest.raises(FileNotFoundError):
        extract_clients(source_dir=missing_dir)


@patch("src.ingestion.extract_clients.upload_file")
@patch("src.ingestion.extract_clients.ensure_bucket_exist")
@patch("src.ingestion.extract_clients.get_client")
def test_extract_clients_returns_zero_when_no_csv(
    mock_get_client,
    mock_ensure_bucket,
    mock_upload_file,
    tmp_path: Path,
):
    mock_get_client.return_value = MagicMock()

    count = extract_clients(source_dir=tmp_path, ingestion_date="2026-12-11")

    assert count == 0
    mock_upload_file.assert_not_called()


@patch("src.ingestion.extract_clients.upload_file")
@patch("src.ingestion.extract_clients.ensure_bucket_exist")
@patch("src.ingestion.extract_clients.get_client")
def test_extract_clients_uploads_all_csv_files(
    mock_get_client,
    mock_ensure_bucket,
    mock_upload_file,
    tmp_path: Path,
):
    fake_client = MagicMock()
    mock_get_client.return_value = fake_client

    (tmp_path / "freshmarket_commandes.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    (tmp_path / "norddrive_commandes.csv").write_text("a;b\n3;4\n", encoding="utf-8")
    (tmp_path / "ignore.txt").write_text("not a csv", encoding="utf-8")

    count = extract_clients(
        source_dir=tmp_path,
        ingestion_date="2026-12-11",
        bucket_name="bronze",
    )

    assert count == 2
    assert mock_upload_file.call_count == 2
    uploaded_keys = [
        call.kwargs["storage_name"] for call in mock_upload_file.call_args_list
    ]
    assert uploaded_keys == [
        "clients/freshmarket/ingestion_date=2026-12-11/freshmarket_commandes.csv",
        "clients/norddrive/ingestion_date=2026-12-11/norddrive_commandes.csv",
    ]
