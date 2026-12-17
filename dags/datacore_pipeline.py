from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.utils.task_group import TaskGroup


# INGEST
def run_extract_fluxpro():
    from src.ingestion.extract_fluxpro import extract_fluxpro_db

    extract_fluxpro_db()


def run_extract_clients():
    from src.ingestion.extract_clients import extract_clients

    extract_clients()


def run_extract_historique():
    from src.ingestion.extract_historique import extract_historique

    extract_historique()


def run_extract_transflow_api():
    from src.ingestion.extract_transflow import extract_transflow_api

    extract_transflow_api()


def run_extract_transflow_scraping():
    from src.ingestion.scrap_transflow import scrap_transflow

    scrap_transflow()


# TRANSFORM
def run_transform_fluxpro():
    from src.transformation.transform_fluxpro import transform_fluxpro

    transform_fluxpro()


def run_transform_clients():
    from src.transformation.transform_clients import transform_clients

    transform_clients()


def run_transform_historique():
    from src.transformation.transform_historique import transform_historique

    transform_historique()


def run_transform_transflow():
    from src.transformation.transform_transflow import transform_transflow

    transform_transflow()


# STAGING
def run_loading_staging():
    from src.loading.loading_staging import loading_staging

    loading_staging()


# DATAWAREHOUSE
def run_loading_dwh():
    from src.loading.loading_dwh import init_dwh

    init_dwh()


default_args = {
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="datacore_pipeline",
    start_date=datetime(2026, 12, 17),
    schedule="@daily",
    catchup=False,
    default_args=default_args,
    tags=["datacore", "etl"],
) as dag:
    with TaskGroup("bronze_ingestion") as bronze_group:
        t_ext_fluxpro = PythonOperator(
            task_id="extract_fluxpro",
            python_callable=run_extract_fluxpro,
        )
        t_ext_clients = PythonOperator(
            task_id="extract_clients", python_callable=run_extract_clients
        )
        t_ext_historique = PythonOperator(
            task_id="extract_historique", python_callable=run_extract_historique
        )
        t_ext_transflow = PythonOperator(
            task_id="extract_transflow_api", python_callable=run_extract_transflow_api
        )
        t_scrap_transflow = PythonOperator(
            task_id="scrap_transflow", python_callable=run_extract_transflow_scraping
        )

    with TaskGroup("silver_transformation") as silver_group:
        t_trf_fluxpro = PythonOperator(
            task_id="transform_fluxpro",
            python_callable=run_transform_fluxpro,
        )
        t_trf_clients = PythonOperator(
            task_id="transform_clients", python_callable=run_transform_clients
        )
        t_trf_historique = PythonOperator(
            task_id="transform_historique", python_callable=run_transform_historique
        )
        t_trf_transflow = PythonOperator(
            task_id="transform_transflow", python_callable=run_transform_transflow
        )

    t_staging = PythonOperator(
        task_id="loading_staging",
        python_callable=run_loading_staging,
    )

    t_dwh = PythonOperator(task_id="init_dwh", python_callable=run_loading_dwh)

    # Dépendances :
    t_ext_fluxpro >> t_trf_fluxpro
    [t_ext_transflow, t_scrap_transflow] >> t_trf_transflow
    t_ext_clients >> t_trf_clients
    t_ext_historique >> t_trf_historique
    silver_group >> t_staging >> t_dwh
