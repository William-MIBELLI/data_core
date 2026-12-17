import logging
from datetime import datetime
from pathlib import Path
from subprocess import run

from src.config import BASE_DIR, DWH_DB, POSTGRES_USER
from src.utils.logger import setup_logging

logger = logging.getLogger(__name__)

BACKUP_DIR = BASE_DIR / "backups"


def backup_db_full():
    logger.info("Starting backup OMEGABI (Full)")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    run_date = datetime.now().strftime("%Y%m%d_%H%M%S")
    dump_path = BACKUP_DIR / f"{run_date}_omegabi_FULL.dump"

    with open(dump_path, "wb") as f:
        run(
            [
                "docker",
                "exec",
                "datacore_postgres",
                "pg_dump",
                "-U",
                POSTGRES_USER or "admin",
                "-d",
                DWH_DB,
                "-Fc",
            ],
            stdout=f,
            check=True,
        )
    logger.info("Full backup (OMEGABI) done : %s", dump_path)


def backup_db_partial():
    logger.info("Starting backup DWH (partial)")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    run_date = datetime.now().strftime("%Y%m%d_%H%M%S")
    dump_path = BACKUP_DIR / f"{run_date}_omegabi_DWH.dump"

    with open(dump_path, "wb") as f:
        run(
            [
                "docker",
                "exec",
                "datacore_postgres",
                "pg_dump",
                "-U",
                POSTGRES_USER or "admin",
                "-d",
                DWH_DB,
                "-Fc",
                "-n",
                "dwh",
            ],
            stdout=f,
            check=True,
        )
    logger.info("Partial backup (DWH) done : %s", dump_path)


def restore_db(backup_path: Path | None = None):
    logger.info("Starting OMEGABI reset")
    if not backup_path:
        dumps = sorted(BACKUP_DIR.glob("*_omegabi_FULL.dump"))
        if not dumps:
            raise FileNotFoundError(f"No backup found in {BACKUP_DIR}")

        backup_path = dumps[-1]

    with open(backup_path, "rb") as f:
        run(
            [
                "docker",
                "exec",
                "-i",
                "datacore_postgres",
                "pg_restore",
                "-U",
                POSTGRES_USER or "admin",
                "-d",
                DWH_DB,
                "--clean",
                "--if-exists",
            ],
            stdin=f,
            check=True,
        )

    logger.info("OMEGABI reset done")


if __name__ == "__main__":
    setup_logging()
    backup_db_full()
    backup_db_partial()
