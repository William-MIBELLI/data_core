import logging

from src.config import DWH_DB, STAGING_DB
from src.loading.loading_dwh import load_dim_client
from src.utils.db_client import get_connection
from src.utils.logger import setup_logging

logger = logging.getLogger(__name__)


def update_client_demo(stagingdb: str = STAGING_DB, dwh_db: str = DWH_DB):
    with get_connection(db_name=stagingdb) as con:
        con.execute("""
                    UPDATE clients
                    SET nom = 'FRESHMARKETO', secteur='Tacos'
                    WHERE clients.id = 2
                    """)
        row = con.execute("SELECT * FROM clients WHERE clients.id = 2").fetchone()
        logger.info("Updated client : %s", row)

    with get_connection(db_name=dwh_db) as con:
        load_dim_client(con=con)

        dim_client = con.execute("SELECT * FROM dwh.dim_client ORDER BY client_id, client_sk").fetchall()
        for client in dim_client:
            logger.info("Client : %s", client)


if __name__ == "__main__":
    setup_logging()
    update_client_demo()
