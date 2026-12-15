import logging

import duckdb

from src.config import S3_ACCESS_KEY, S3_ENDPOINT, S3_SECRET_KEY

logger = logging.getLogger(__name__)


def get_duckdb_client():
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs;")

    endpoint = S3_ENDPOINT.replace("http://", "").replace("https://", "")

    con.execute(f"""
                CREATE SECRET my_secret (
                    TYPE s3,
                    KEY_ID '{S3_ACCESS_KEY}',
                    SECRET '{S3_SECRET_KEY}',
                    ENDPOINT '{endpoint}',
                    REGION 'us-east-1',
                    URL_STYLE 'path',
                    USE_SSL false
                ); 
                """)

    return con


def log_start(ressource: str) -> None:
    logger.info(f" Starting {ressource} transformation ".center(50, "-"))


def log_difference(ressource: str, raw_count: int, clean_count: int) -> None:
    logger.info(
        "%s cleaned: %d raw rows -> %d clean rows (%d dropped)",
        ressource,
        raw_count,
        clean_count,
        raw_count - clean_count,
    )


def log_end(ressource: str, count: int) -> None:
    logger.info("%s written to Silver, (%d)", ressource, count)
    logger.info(f"{ressource} transformation done.".center(50, "-"))


def log_insert_done(path: str, table: str, count: int):
    logger.info("Copy from %s -> %s : %s rows", path, table, count)


def log_insert_start(table: str, path: str) -> None:
    logger.info("Currently loading : %s -> %s", table, path)
