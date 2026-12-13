import duckdb

from src.config import S3_ACCESS_KEY, S3_ENDPOINT, S3_SECRET_KEY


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

def build_path():
    pass