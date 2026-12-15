import datetime
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import duckdb

from src.transformation.transform_clients import transform_clients
from src.transformation.transform_fluxpro import transform_fluxpro
from src.transformation.transform_historique import transform_historique
from src.transformation.transform_transflow import transform_transflow


class LocalS3DuckDB:
    """Wrapper DuckDB en mémoire qui redirige s3://bronze et s3://silver vers tmp_path."""

    def __init__(self, bronze_dir: Path, silver_dir: Path) -> None:
        self._con = duckdb.connect()
        self._bronze = bronze_dir.as_posix()
        self._silver = silver_dir.as_posix()

    def execute(self, query: str, *args, **kwargs):
        rewritten = query.replace("s3://bronze/", f"{self._bronze}/").replace(
            "s3://silver/", f"{self._silver}/"
        )
        return self._con.execute(rewritten, *args, **kwargs)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._con.close()


def _write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


@patch("src.transformation.transform_historique.ensure_bucket_exist")
@patch("src.transformation.transform_historique.get_client")
@patch("src.transformation.transform_historique.get_duckdb_client")
def test_transform_historique_cleans_and_partitions_by_year(
    mock_duckdb,
    mock_s3_client,
    mock_ensure_bucket,
    tmp_path: Path,
):
    bronze = tmp_path / "bronze"
    silver = tmp_path / "silver"
    (silver / "historique").mkdir(parents=True)

    _write_file(
        bronze
        / "historique/expeditions/ingestion_date=2026-12-11/omega_historique_expeditions.csv",
        (
            "id,client,entrepot,categorie_produit,date_expedition,poids_kg,delai_livraison_jour,cout_transport_eur,statut\n"
            "1,MedioTex,Lille,Textile,2024-04-11,10.5,2,45.0,Livree\n"
            "1,MedioTex,Lille,Textile,2024-04-11,10.5,2,45.0,Livree\n"
            "2,NordDrive,Lyon,Pieces auto,2025-08-20,5.0,1,20.0,Retardee\n"
            "3,FreshMarket,Marseille,Alimentaire,2025-09-01,-2.0,1,15.0,Livree\n"
        ),
    )

    mock_s3_client.return_value = MagicMock()
    mock_duckdb.return_value = LocalS3DuckDB(bronze, silver)

    count = transform_historique(
        ingestion_date="2026-12-11", bronze_bucket="bronze", silver_bucket="silver"
    )

    assert count == 2
    assert (silver / "historique/expeditions/annee=2024").exists()
    assert (silver / "historique/expeditions/annee=2025").exists()


@patch("src.transformation.transform_fluxpro.FLUXPRO_TABLES", ["clients"])
@patch("src.transformation.transform_fluxpro.ensure_bucket_exist")
@patch("src.transformation.transform_fluxpro.get_client")
@patch("src.transformation.transform_fluxpro.get_duckdb_client")
def test_transform_fluxpro_deduplicates_and_excludes_ingestion_date(
    mock_duckdb,
    mock_s3_client,
    mock_ensure_bucket,
    tmp_path: Path,
):
    bronze = tmp_path / "bronze"
    silver = tmp_path / "silver"
    (silver / "fluxpro").mkdir(parents=True)

    _write_file(
        bronze / "fluxpro/clients/ingestion_date=2026-12-11/clients.csv",
        (
            "id,code,nom,secteur\n"
            "1,NORDDRIVE,NordDrive,Pieces auto\n"
            "1,NORDDRIVE,NordDrive,Pieces auto\n"
            ",INVALID,Bad,None\n"
        ),
    )

    mock_s3_client.return_value = MagicMock()
    mock_duckdb.return_value = LocalS3DuckDB(bronze, silver)

    tables_count = transform_fluxpro(
        ingestion_date="2026-12-11", bronze_bucket="bronze", silver_bucket="silver"
    )

    assert tables_count == 1
    out_file = silver / "fluxpro/clients.parquet"
    assert out_file.exists()

    con = duckdb.connect()
    columns = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM '{out_file.as_posix()}'").fetchall()]
    rows = con.execute(f"SELECT * FROM '{out_file.as_posix()}'").fetchall()
    con.close()

    assert "ingestion_date" not in columns
    assert len(rows) == 1


@patch("src.transformation.transform_clients.ensure_bucket_exist")
@patch("src.transformation.transform_clients.get_client")
@patch("src.transformation.transform_clients.get_duckdb_client")
def test_transform_clients_normalizes_dates_units_booleans_and_merges(
    mock_duckdb,
    mock_s3_client,
    mock_ensure_bucket,
    tmp_path: Path,
):
    bronze = tmp_path / "bronze"
    silver = tmp_path / "silver"
    (silver / "clients_commandes").mkdir(parents=True)

    _write_file(
        bronze / "clients/norddrive/ingestion_date=2026-12-11/norddrive_commandes.csv",
        (
            "ref_commande;date_cde;reference_piece;designation;qte;poids_unitaire_g;entrepot\n"
            "ND-1;19-07-2026;SKU-10001;Plaquette;5;2500;OMG-LIL\n"
            "ND-1;19-07-2026;SKU-10001;Plaquette;5;2500;OMG-LIL\n"
            "ND-2;2026-05-15;SKU-10002;Disque;;500;OMG-LYO\n"
        ),
    )
    _write_file(
        bronze / "clients/freshmarket/ingestion_date=2026-12-11/freshmarket_commandes.csv",
        (
            "id_commande_client,date_reception,code_article,libelle_produit,quantite_commandee,chaine_froid_requise,site_livraison\n"
            "FM-1,17/01/2025,SKU-20011,Yaourt,10,OUI,OMG-MAR\n"
            "FM-2,bad-date,SKU-20012,Lait,5,NON,OMG-LYO\n"
        ),
    )
    _write_file(
        bronze / "clients/mediotex/ingestion_date=2026-12-11/mediotex_commandes.csv",
        (
            "numero_cde,date,sku,description,quantite,entrepot_destination\n"
            "MTX-1,2025-03-05,SKU-30022,Jean,8,OMG-LYO\n"
            "MTX-2,14-04-2025,SKU-30023,Veste,3,OMG-LIL\n"
            "MTX-3,07/06/2026,SKU-30024,Short,2,OMG-MAR\n"
        ),
    )

    mock_s3_client.return_value = MagicMock()
    mock_duckdb.return_value = LocalS3DuckDB(bronze, silver)

    merged_count = transform_clients(
        ingestion_date="2026-12-11", bronze_bucket="bronze", silver_bucket="silver"
    )

    assert merged_count == 5
    out_file = silver / "clients_commandes/commandes_clients.parquet"
    assert out_file.exists()

    con = duckdb.connect()
    rows = con.execute(
        f"""
        SELECT client_code, commande_id, date_commande, poids_kg, chaine_froid_requise
        FROM '{out_file.as_posix()}'
        ORDER BY client_code, commande_id
        """
    ).fetchall()
    con.close()

    assert rows == [
        ("FRESHMARKET", "FM-1", datetime.date(2025, 1, 17), None, True),
        ("MEDIOTEX", "MTX-1", datetime.date(2025, 3, 5), None, None),
        ("MEDIOTEX", "MTX-2", datetime.date(2025, 4, 14), None, None),
        ("MEDIOTEX", "MTX-3", datetime.date(2026, 6, 7), None, None),
        ("NORDDRIVE", "ND-1", datetime.date(2026, 7, 19), 2.5, None),
    ]


@patch("src.transformation.transform_transflow.ensure_bucket_exist")
@patch("src.transformation.transform_transflow.get_client")
@patch("src.transformation.transform_transflow.get_duckdb_client")
def test_transform_transflow_applies_gdpr_and_reconciles_api_and_scraping(
    mock_duckdb,
    mock_s3_client,
    mock_ensure_bucket,
    tmp_path: Path,
):
    bronze = tmp_path / "bronze"
    silver = tmp_path / "silver"
    (silver / "transflow").mkdir(parents=True)

    _write_file(
        bronze / "transflow/transporteurs/ingestion_date=2026-12-11/transporteurs.json",
        json.dumps([{"id": 1, "nom": "RapidFret", "contact": "contact@rapidfret.example"}]),
    )
    _write_file(
        bronze / "transflow/tournees/ingestion_date=2026-12-11/tournees.json",
        json.dumps(
            [
                {
                    "id": 1,
                    "transporteur_id": 1,
                    "date": "2025-12-24",
                    "vehicule_id": "vh-004",
                    "chauffeur": "Yanis L.",
                }
            ]
        ),
    )
    _write_file(
        bronze / "transflow/livraisons/ingestion_date=2026-12-11/livraisons.json",
        json.dumps(
            [
                {
                    "id": 1,
                    "tournee_id": 1,
                    "tracking_number": "OMG0000001",
                    "adresse_livraison": "11 rue de la Republique, Toulon",
                    "statut": "Livree",
                    "heure_estimee": "15:15",
                    "heure_reelle": "16:45",
                }
            ]
        ),
    )
    _write_file(
        bronze / "transflow/scraping/ingestion_date=2026-12-11/livraisons.json",
        json.dumps(
            [
                {
                    "tracking_number": "OMG0000001",
                    "Statut": "Livree",
                    "Adresse de livraison": "11 rue de la Republique, Toulon",
                    "Heure estimee": "15:15",
                    "Heure reelle": "16:45",
                    "Tournee": "1",
                },
                {
                    "tracking_number": "OMG0000999",
                    "Statut": "En cours",
                    "Adresse de livraison": "5 avenue Jean Jaures, Lyon",
                    "Heure estimee": "14:00",
                    "Heure reelle": "-",
                    "Tournee": "1",
                },
            ]
        ),
    )

    mock_s3_client.return_value = MagicMock()
    mock_duckdb.return_value = LocalS3DuckDB(bronze, silver)

    total = transform_transflow(
        ingestion_date="2026-12-11", bronze_bucket="bronze", silver_bucket="silver"
    )

    assert total == 4  # 1 transporteur + 1 tournee + 2 livraisons dédoublonnées

    con = duckdb.connect()
    transporteur = con.execute(
        f"SELECT nom, contact_hash FROM '{(silver / 'transflow/transporteurs.parquet').as_posix()}'"
    ).fetchone()
    tournee = con.execute(
        f"SELECT vehicule_id, chauffeur_hash FROM '{(silver / 'transflow/tournees.parquet').as_posix()}'"
    ).fetchone()
    livraisons = con.execute(
        f"""
        SELECT tracking_number, source, ville_livraison, heure_reelle
        FROM '{(silver / 'transflow/livraisons.parquet').as_posix()}'
        ORDER BY tracking_number
        """
    ).fetchall()
    con.close()

    assert transporteur is not None
    assert transporteur[0] == "RapidFret"
    assert "@" not in transporteur[1] and len(transporteur[1]) == 64

    assert tournee is not None
    assert tournee[0] == "VH-004"
    assert tournee[1] != "Yanis L." and len(tournee[1]) == 64

    assert livraisons == [
        ("OMG0000001", "api", "TOULON", datetime.time(16, 45)),
        ("OMG0000999", "scraping", "LYON", None),
    ]
