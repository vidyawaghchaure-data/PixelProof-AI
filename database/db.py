"""Optional MySQL helper (used by test_db.py).

The analysis history itself is stored in SQLite (database/store.py) so the
app works even if MySQL is not running.
"""
from config import Config


def get_db_connection():
    import mysql.connector  # pip install mysql-connector-python

    return mysql.connector.connect(
        host=Config.DATABASE_HOST,
        port=Config.DATABASE_PORT,
        user=Config.DATABASE_USER,
        password=Config.DATABASE_PASSWORD,
        database=Config.DATABASE_NAME,
    )
