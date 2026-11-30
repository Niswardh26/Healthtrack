import sqlite3
from pathlib import Path


# Keep the database in the project root and the schema beside this module.
DATABASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = DATABASE_DIR.parent
DATABASE_PATH = PROJECT_ROOT / "healthtrack.db"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_db_connection() -> sqlite3.Connection:
    """Open a database connection with named-row access and foreign keys enabled."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute("PRAGMA foreign_keys = ON")
    except sqlite3.Error:
        connection.close()
        raise
    return connection


def init_db() -> None:
    """Create the database schema from database/schema.sql."""
    connection = get_db_connection()
    try:
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        connection.executescript(schema)
        connection.commit()
    except (OSError, sqlite3.Error):
        connection.rollback()
        raise
    finally:
        connection.close()