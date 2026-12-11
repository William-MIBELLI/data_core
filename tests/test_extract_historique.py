from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.ingestion.extract_historique import build_s3_key, extract_historique


def test_build_s3_key_formats_hive_partition():
    key = build_s3_key(run_date="2026-12-11")
    assert (
        key
        == "historique/expeditions/ingestion_date=2026-12-11/omega_historique_expeditions.csv"
    )


def test_extract_historique_raises_when_dir_missing(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        extract_historique(source_dir=tmp_path / "missing")


def test_extract_historique_raises_when_file_missing(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        extract_historique(source_dir=tmp_path)


@patch("src.ingestion.extract_historique.upload_file")
@patch("src.ingestion.extract_historique.ensure_bucket_exist")
@patch("src.ingestion.extract_historique.get_client")
def test_extract_historique_uploads_file(
    mock_get_client,
    mock_ensure_bucket,
    mock_upload_file,
    tmp_path: Path,
):
    mock_get_client.return_value = MagicMock()
    csv_file = tmp_path / "omega_historique_expeditions.csv"
    csv_file.write_text("id,client\n1,MedioTex\n", encoding="utf-8")

    count = extract_historique(
        source_dir=tmp_path,
        ingestion_date="2026-12-11",
        bucket_name="bronze",
    )

    assert count == 1
    mock_upload_file.assert_called_once()
    assert mock_upload_file.call_args.kwargs["path"] == csv_file
    assert (
        mock_upload_file.call_args.kwargs["storage_name"]
        == "historique/expeditions/ingestion_date=2026-12-11/omega_historique_expeditions.csv"
    )
