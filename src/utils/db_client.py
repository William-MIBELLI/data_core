from typing import LiteralString, cast

import psycopg

from src.config import (
    POSTGRES_HOST,
    POSTGRES_PASSWORD,
    POSTGRES_PORT,
    POSTGRES_USER,
)


def get_connection(db_name: str) -> psycopg.Connection:
    return psycopg.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        dbname=db_name,
    )


def get_row_count(table: str, con: psycopg.Connection) -> int:
    query = cast(LiteralString, f"SELECT COUNT(*) FROM {table}")
    row = con.execute(query).fetchone()

    return row[0] if row else 0
