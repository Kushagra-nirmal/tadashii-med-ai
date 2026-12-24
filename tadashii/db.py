"""SQLite storage helpers.

The database path comes from ``app.config["DATABASE"]`` when an app context
is active (tests point it at a temporary file); otherwise it defaults to
``instance/tadashii_demo.db`` next to the project, as before.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from flask import current_app, has_app_context

PROJECT_DIR = Path(__file__).resolve().parent.parent
INSTANCE_DIR = PROJECT_DIR / "instance"
DATABASE_PATH = INSTANCE_DIR / "tadashii_demo.db"


def get_db() -> sqlite3.Connection:
    if has_app_context():
        database_path = Path(current_app.config.get("DATABASE", DATABASE_PATH))
    else:
        database_path = DATABASE_PATH
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def db_session() -> Iterator[sqlite3.Connection]:
    connection = get_db()
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize_database() -> None:
    with db_session() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS journal_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entry_date TEXT NOT NULL,
                title TEXT NOT NULL,
                symptoms TEXT NOT NULL DEFAULT '',
                notes TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
