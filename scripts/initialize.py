"""Initialize data directories and the SQLite experiment index."""

from backend.storage.database import DB_PATH, initialize

if __name__ == "__main__":
    initialize()
    print(f"Initialized experiment database: {DB_PATH}")
