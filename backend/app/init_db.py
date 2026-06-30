"""
Run this once to create the SQLite tables before starting the server.

    python -m app.init_db
"""

from app.core.database import init_db

if __name__ == "__main__":
    init_db()
    print("Database initialized at app/data/skill_fingerprint.db")
