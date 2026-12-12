
import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent
ENV_FILE = PROJECT_ROOT / ".env"

# Load the exact project .env file.
load_dotenv(dotenv_path=ENV_FILE, override=True)

print("Project folder:", PROJECT_ROOT)
print(".env file exists:", ENV_FILE.is_file())
print("Database configured:", os.getenv("DB_NAME"))
print("Connecting to MySQL...")

from database.db import get_db_connection

connection = None
cursor = None

try:
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT DATABASE(), VERSION()")
    database_name, mysql_version = cursor.fetchone()

    print("\nDatabase connection successful!")
    print("Connected database:", database_name)
    print("MySQL version:", mysql_version)

    cursor.execute("SHOW TABLES")
    tables = cursor.fetchall()

    print("Tables:", [table[0] for table in tables])

except Exception as error:
    print("\nDatabase connection failed.")
    print("Error:", error)

finally:
    if cursor is not None:
        cursor.close()

    if connection is not None and connection.is_connected():
        connection.close()
