from unittest.mock import MagicMock, patch

import pytest

from src.ingestion.extract_transflow import (
    build_s3_key,
    extract_transflow_api,
    fetch_resource,
)


def test_build_s3_key_formats_hive_partition():
    key = build_s3_key(resource_name="tournees", run_date="2026-12-11")
    assert key == "transflow/tournees/ingestion_date=2026-12-11/tournees.json"


def test_extract_transflow_api_raises_when_api_key_missing():
    with pytest.raises(ValueError, match="API KEY"):
        extract_transflow_api(api_key="")


def test_fetch_resource_handles_plain_list_response():
    session = MagicMock()
    response = MagicMock()
    response.json.return_value = [{"id": 1, "nom": "RapidFret"}]
    session.get.return_value = response

    records = fetch_resource(ressource="transporteurs", session=session)

    assert records == [{"id": 1, "nom": "RapidFret"}]
    assert session.get.call_count == 1
    response.raise_for_status.assert_called_once()


def test_fetch_resource_handles_paginated_response():
    session = MagicMock()
    page_1 = MagicMock()
    page_1.json.return_value = {
        "page": 1,
        "total_pages": 2,
        "results": [{"id": 1}, {"id": 2}],
    }
    page_2 = MagicMock()
    page_2.json.return_value = {
        "page": 2,
        "total_pages": 2,
        "results": [{"id": 3}],
    }
    session.get.side_effect = [page_1, page_2]

    records = fetch_resource(ressource="tournees", session=session)

    assert records == [{"id": 1}, {"id": 2}, {"id": 3}]
    assert session.get.call_count == 2


@patch("src.ingestion.extract_transflow.upload_bytes")
@patch("src.ingestion.extract_transflow.ensure_bucket_exist")
@patch("src.ingestion.extract_transflow.get_client")
@patch("src.ingestion.extract_transflow.requests.Session")
def test_extract_transflow_api_uploads_all_resources(
    mock_session_cls,
    mock_get_client,
    mock_ensure_bucket,
    mock_upload_bytes,
):
    session = mock_session_cls.return_value.__enter__.return_value
    resp_transporteurs = MagicMock()
    resp_transporteurs.json.return_value = [{"id": 1}]
    resp_livraisons = MagicMock()
    resp_livraisons.json.return_value = {
        "page": 1,
        "total_pages": 1,
        "results": [{"id": 10}, {"id": 11}],
    }
    resp_tournees = MagicMock()
    resp_tournees.json.return_value = {
        "page": 1,
        "total_pages": 1,
        "results": [{"id": 20}],
    }
    session.get.side_effect = [resp_transporteurs, resp_livraisons, resp_tournees]
    mock_get_client.return_value = MagicMock()

    total = extract_transflow_api(
        bucket_name="bronze",
        ingestion_date="2026-12-11",
        api_key="test-key",
    )

    assert total == 4
    assert mock_upload_bytes.call_count == 3
    session.headers.update.assert_called_once_with({"X-API-Key": "test-key"})
