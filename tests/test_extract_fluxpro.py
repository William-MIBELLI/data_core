from unittest.mock import MagicMock, patch

from src.ingestion.extract_fluxpro import (
    build_s3_fluxpro_key,
    extract_fluxpro_db,
    fetch_data_from_tables,
    get_tables,
)


def test_build_s3_fluxpro_key_formats_hive_partition():
    key = build_s3_fluxpro_key(table_name="commandes", run_date="2026-12-11")
    assert key == "fluxpro/commandes/ingestion_date=2026-12-11/commandes.csv"


def test_get_tables_returns_list_of_table_names():
    conn = MagicMock()
    cursor = conn.cursor.return_value.__enter__.return_value
    cursor.fetchall.return_value = [("clients",), ("commandes",), ("stocks",)]

    tables = get_tables(conn=conn)

    assert tables == ["clients", "commandes", "stocks"]


def test_get_tables_returns_empty_list_when_none_found():
    conn = MagicMock()
    cursor = conn.cursor.return_value.__enter__.return_value
    cursor.fetchall.return_value = []

    assert get_tables(conn=conn) == []


def test_fetch_data_from_tables_streams_copy_chunks():
    conn = MagicMock()
    cursor = conn.cursor.return_value.__enter__.return_value
    cursor.copy.return_value.__enter__.return_value = [
        b"id,nom\n",
        b"1,FreshMarket\n",
    ]

    result = fetch_data_from_tables(conn=conn, table="clients")

    assert result == b"id,nom\n1,FreshMarket\n"


@patch("src.ingestion.extract_fluxpro.upload_bytes")
@patch("src.ingestion.extract_fluxpro.ensure_bucket_exist")
@patch("src.ingestion.extract_fluxpro.get_client")
@patch("src.ingestion.extract_fluxpro.get_connection")
def test_extract_fluxpro_db_uploads_each_table(
    mock_get_connection,
    mock_get_client,
    mock_ensure_bucket,
    mock_upload_bytes,
):
    conn = mock_get_connection.return_value.__enter__.return_value
    cursor = conn.cursor.return_value.__enter__.return_value
    cursor.fetchall.return_value = [("clients",), ("entrepots",)]
    cursor.copy.return_value.__enter__.side_effect = [
        [b"id,nom\n1,FreshMarket\n"],
        [b"id,ville\n1,Lyon\n"],
    ]
    mock_get_client.return_value = MagicMock()

    count = extract_fluxpro_db(ingestion_date="2026-12-11", bucket_name="bronze")

    assert count == 2
    assert mock_upload_bytes.call_count == 2
    uploaded_keys = [
        call.kwargs["storage_key"] for call in mock_upload_bytes.call_args_list
    ]
    assert uploaded_keys == [
        "fluxpro/clients/ingestion_date=2026-12-11/clients.csv",
        "fluxpro/entrepots/ingestion_date=2026-12-11/entrepots.csv",
    ]
