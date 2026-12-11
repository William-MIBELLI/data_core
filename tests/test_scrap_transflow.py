from unittest.mock import MagicMock, patch

import pytest
from requests import RequestException

from src.ingestion.scrap_transflow import (
    USER_AGENTS,
    build_headers,
    build_s3_key,
    scrap_details,
    scrap_transflow,
)

SAMPLE_INDEX_HTML = """
<html><body>
  <a href="/accueil">Accueil</a>
  <a href="/portail-transporteur/colis/OMG0000001">OMG0000001</a>
  <a href="/portail-transporteur/colis/OMG0000002">OMG0000002</a>
</body></html>
"""

SAMPLE_DETAIL_HTML = """
<html><body>
  <table>
    <tr><th>Statut</th><td><span class="badge"> Livree </span></td></tr>
    <tr><th>Adresse de livraison</th><td>11 rue de la Republique, Toulon</td></tr>
    <tr><th>Heure estimee</th><td>15:15</td></tr>
    <tr><th>Heure reelle</th><td>16:45</td></tr>
    <tr><th>Tournee</th><td>1</td></tr>
  </table>
</body></html>
"""


def test_build_s3_key_formats_hive_partition():
    key = build_s3_key(run_date="2026-12-11")
    assert key == "transflow/scraping/ingestion_date=2026-12-11/livraisons.json"


def test_build_headers_returns_valid_user_agent():
    headers = build_headers()
    assert headers["user-agent"] in USER_AGENTS


def test_scrap_details_parses_html_table():
    session = MagicMock()
    response = MagicMock()
    response.text = SAMPLE_DETAIL_HTML
    session.get.return_value = response

    result = scrap_details(livraison_id="OMG0000001", session=session)

    assert result == {
        "tracking_number": "OMG0000001",
        "Statut": "Livree",
        "Adresse de livraison": "11 rue de la Republique, Toulon",
        "Heure estimee": "15:15",
        "Heure reelle": "16:45",
        "Tournee": "1",
    }


def test_scrap_details_returns_none_on_http_error():
    session = MagicMock()
    session.get.side_effect = RequestException("404 Not Found")

    result = scrap_details(livraison_id="OMG9999999", session=session)

    assert result is None


@patch("src.ingestion.scrap_transflow.upload_bytes")
@patch("src.ingestion.scrap_transflow.ensure_bucket_exist")
@patch("src.ingestion.scrap_transflow.get_client")
@patch("src.ingestion.scrap_transflow.requests.Session")
def test_scrap_transflow_crawls_valid_links_and_uploads(
    mock_session_cls,
    mock_get_client,
    mock_ensure_bucket,
    mock_upload_bytes,
):
    session = mock_session_cls.return_value.__enter__.return_value
    index_response = MagicMock(text=SAMPLE_INDEX_HTML)
    detail_response = MagicMock(text=SAMPLE_DETAIL_HTML)
    session.get.side_effect = [index_response, detail_response, detail_response]
    mock_get_client.return_value = MagicMock()

    count = scrap_transflow(ingestion_date="2026-12-11", bucket_name="bronze")

    assert count == 2
    mock_upload_bytes.assert_called_once()
    assert (
        mock_upload_bytes.call_args.kwargs["storage_key"]
        == "transflow/scraping/ingestion_date=2026-12-11/livraisons.json"
    )


@patch("src.ingestion.scrap_transflow.ensure_bucket_exist")
@patch("src.ingestion.scrap_transflow.get_client")
@patch("src.ingestion.scrap_transflow.requests.Session")
def test_scrap_transflow_reraises_when_portal_unreachable(
    mock_session_cls,
    mock_get_client,
    mock_ensure_bucket,
):
    session = mock_session_cls.return_value.__enter__.return_value
    session.get.side_effect = RequestException("Connection refused")
    mock_get_client.return_value = MagicMock()

    with pytest.raises(RequestException):
        scrap_transflow(ingestion_date="2026-12-11", bucket_name="bronze")
