import psycopg
from common.config import POSTGRES_URL


def get_connection():
    return psycopg.connect(
        POSTGRES_URL,
        connect_timeout=5
    )


def check_postgres():
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
            return cursor.fetchone()[0] == 1