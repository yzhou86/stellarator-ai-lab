from __future__ import annotations

import sqlite3
import threading

from ..config import DB_PATH

_LOCK = threading.Lock()


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=10, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def initialize() -> None:
    with _LOCK, connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS experiments (
                simulation_id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                prompt TEXT NOT NULL,
                status TEXT NOT NULL,
                physics_model TEXT NOT NULL,
                solver TEXT NOT NULL,
                parameters TEXT NOT NULL,
                summary TEXT NOT NULL,
                report TEXT NOT NULL
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_experiments_created_at ON experiments(created_at DESC)"
        )


initialize()
