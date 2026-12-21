"""SQLite-backed preferences and episodic memory."""

import sqlite3
from datetime import datetime, timezone


class MemoryStore:
    """Store consent-based preferences and episodes for individual users."""

    def __init__(self, db_path):
        """Open the database and create the memory tables."""
        self._db_path = db_path
        self._memory = str(db_path) == ":memory:"
        self._connection = sqlite3.connect(db_path) if self._memory else None
        connection = self._connection or sqlite3.connect(db_path)
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS preferences (
                user_id TEXT NOT NULL,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(user_id, key)
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS episodes (
                user_id TEXT NOT NULL,
                summary TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()
        if not self._memory:
            connection.close()

    def _connect(self):
        return self._connection or sqlite3.connect(self._db_path)

    def _close(self, connection):
        if not self._memory:
            connection.close()

    @staticmethod
    def _timestamp():
        return datetime.now(timezone.utc).isoformat()

    def remember(self, user_id, key, value, consent):
        """Remember an allowed preference after explicit consent."""
        if consent is not True:
            raise PermissionError("Consent is required")
        if key not in ("style", "program", "language"):
            raise ValueError("Invalid preference key")

        connection = self._connect()
        try:
            with connection:
                connection.execute(
                """
                INSERT INTO preferences (user_id, key, value, created_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id, key) DO UPDATE SET
                    value = excluded.value,
                    created_at = excluded.created_at
                """,
                (user_id, key, value, self._timestamp()),
            )
        finally:
            self._close(connection)

    def preferences(self, user_id):
        """Return preferences belonging to one user."""
        connection = self._connect()
        try:
            rows = connection.execute(
                "SELECT key, value FROM preferences WHERE user_id = ?",
                (user_id,),
            ).fetchall()
            return {key: value for key, value in rows}
        finally:
            self._close(connection)

    def forget(self, user_id):
        """Delete one user's preferences and return the deleted row count."""
        connection = self._connect()
        try:
            with connection:
                cursor = connection.execute(
                    "DELETE FROM preferences WHERE user_id = ?",
                    (user_id,),
                )
                return cursor.rowcount
        finally:
            self._close(connection)

    def add_episode(self, user_id, summary):
        """Add an episode for one user."""
        connection = self._connect()
        try:
            with connection:
                connection.execute(
                """
                INSERT INTO episodes (user_id, summary, created_at)
                VALUES (?, ?, ?)
                """,
                (user_id, summary, self._timestamp()),
            )
        finally:
            self._close(connection)

    def episodes(self, user_id):
        """Return summaries for episodes belonging to one user."""
        connection = self._connect()
        try:
            rows = connection.execute(
                "SELECT summary FROM episodes WHERE user_id = ? ORDER BY rowid",
                (user_id,),
            ).fetchall()
            return [row[0] for row in rows]
        finally:
            self._close(connection)
