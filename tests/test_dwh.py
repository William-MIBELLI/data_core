import logging
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from scripts import backup_dwh
from src.loading import loading_dwh

# --- Tests DWH ETL (logging, SCD2, quality checks) ---


def test_log_etl_inserts_expected_record():
    con = MagicMock()

    loading_dwh.log_etl(
        con=con,
        table_name="dwh.dim_client",
        rows_loaded=3,
        duration_sec=0.123456,
        status="SUCCESS",
        message="ok",
    )

    con.execute.assert_called_once()
    query, params = con.execute.call_args[0]
    assert "INSERT INTO dwh.etl_logs" in query
    assert params == ("dwh.dim_client", 3, 0.1235, "SUCCESS", "ok")


def test_run_quality_checks_passes_when_valid(monkeypatch):
    con = MagicMock()
    con.execute.return_value.fetchone.return_value = (0,)

    counts = {
        "dwh.dim_temps": 2191,
        "dwh.dim_site": 3,
        "dwh.dim_produit": 30,
        "dwh.dim_transporteur": 6,
        "dwh.dim_client": 3,
        "dwh.fait_commande": 500,
        "dwh.fait_stock": 90,
        "dwh.fait_expedition": 25100,
        "staging.expeditions": 100,
        "staging.historique": 25000,
    }
    monkeypatch.setattr(loading_dwh, "get_row_count", lambda table, con: counts[table])

    loading_dwh.run_quality_checks(con)

    # 1 SELECT duplicates + 1 INSERT into dwh.etl_logs
    assert con.execute.call_count == 2
    insert_query = con.execute.call_args_list[1][0][0]
    assert "INSERT INTO dwh.etl_logs" in insert_query


def test_run_quality_checks_fails_on_duplicate_active_client():
    con = MagicMock()
    con.execute.return_value.fetchone.return_value = (1,)

    with pytest.raises(ValueError, match="duplicate active client_id"):
        loading_dwh.run_quality_checks(con)


def test_run_quality_checks_fails_on_empty_table(monkeypatch):
    con = MagicMock()
    con.execute.return_value.fetchone.return_value = (0,)

    monkeypatch.setattr(
        loading_dwh,
        "get_row_count",
        lambda table, con: 0 if table == "dwh.fait_commande" else 10,
    )

    with pytest.raises(ValueError, match="dwh.fait_commande is empty"):
        loading_dwh.run_quality_checks(con)


def test_run_quality_checks_warns_on_expedition_mismatch(monkeypatch, caplog):
    con = MagicMock()
    con.execute.return_value.fetchone.return_value = (0,)

    counts = {
        "dwh.dim_temps": 2191,
        "dwh.dim_site": 3,
        "dwh.dim_produit": 30,
        "dwh.dim_transporteur": 6,
        "dwh.dim_client": 3,
        "dwh.fait_commande": 500,
        "dwh.fait_stock": 90,
        "dwh.fait_expedition": 25095,
        "staging.expeditions": 100,
        "staging.historique": 25000,
    }
    monkeypatch.setattr(loading_dwh, "get_row_count", lambda table, con: counts[table])

    with caplog.at_level(logging.WARNING):
        loading_dwh.run_quality_checks(con)

    assert "fait_expedition count mismatch" in caplog.text


def test_load_dim_client_runs_scd2_update_then_insert(monkeypatch):
    con = MagicMock()
    monkeypatch.setattr(loading_dwh, "get_row_count", lambda table, con: 4)

    count = loading_dwh.load_dim_client(con)

    assert count == 4
    queries = [call[0][0] for call in con.execute.call_args_list]
    assert "UPDATE dwh.dim_client" in queries[0]
    assert "IS DISTINCT FROM" in queries[0]
    assert "INSERT INTO dwh.dim_client" in queries[1]
    assert "WHERE NOT EXISTS" in queries[1]
    assert "INSERT INTO dwh.etl_logs" in queries[2]


# --- Tests Backup & Restore (C16) ---


def test_backup_db_full_runs_pg_dump(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(backup_dwh, "BACKUP_DIR", tmp_path / "backups")
    mock_run = MagicMock()
    monkeypatch.setattr(backup_dwh, "run", mock_run)

    backup_dwh.backup_db_full()

    mock_run.assert_called_once()
    cmd = mock_run.call_args[0][0]
    kwargs = mock_run.call_args[1]
    assert "pg_dump" in cmd
    assert "-Fc" in cmd
    assert "-n" not in cmd
    assert kwargs["check"] is True
    assert list((tmp_path / "backups").glob("*_omegabi_FULL.dump"))


def test_backup_db_partial_targets_dwh_schema(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(backup_dwh, "BACKUP_DIR", tmp_path / "backups")
    mock_run = MagicMock()
    monkeypatch.setattr(backup_dwh, "run", mock_run)

    backup_dwh.backup_db_partial()

    cmd = mock_run.call_args[0][0]
    assert "pg_dump" in cmd
    assert "-n" in cmd
    assert "dwh" in cmd
    assert list((tmp_path / "backups").glob("*_omegabi_DWH.dump"))


def test_restore_db_picks_latest_full_dump(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(backup_dwh, "BACKUP_DIR", tmp_path)
    (tmp_path / "20261215_100000_omegabi_FULL.dump").write_bytes(b"old")
    latest = tmp_path / "20261217_140000_omegabi_FULL.dump"
    latest.write_bytes(b"latest")
    # Un dump partiel plus récent ne doit PAS être sélectionné
    (tmp_path / "20261217_150000_omegabi_DWH.dump").write_bytes(b"partial")

    restored_content = {}

    def fake_run(cmd, stdin, check):
        restored_content["cmd"] = cmd
        restored_content["bytes"] = stdin.read()
        restored_content["check"] = check

    monkeypatch.setattr(backup_dwh, "run", fake_run)

    backup_dwh.restore_db()

    assert "pg_restore" in restored_content["cmd"]
    assert "--clean" in restored_content["cmd"]
    assert restored_content["bytes"] == b"latest"
    assert restored_content["check"] is True


def test_restore_db_raises_when_no_full_dump(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(backup_dwh, "BACKUP_DIR", tmp_path)

    with pytest.raises(FileNotFoundError):
        backup_dwh.restore_db()
