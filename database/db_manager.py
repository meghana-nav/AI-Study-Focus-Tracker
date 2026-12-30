
import sqlite3
from pathlib import Path


class DatabaseManager:

    def __init__(self, db_name="study_tracker.db"):
        project_root = Path(__file__).resolve().parent.parent
        self.db_path = project_root / db_name
        self.create_tables()

    def get_connection(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def create_tables(self):

        with self.get_connection() as connection:

            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mode TEXT NOT NULL,
                    start_time TEXT NOT NULL,
                    end_time TEXT,
                    duration_seconds REAL DEFAULT 0,
                    visitor_id TEXT
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    event_type TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    duration_seconds REAL DEFAULT 0,
                    FOREIGN KEY (session_id) REFERENCES sessions(id)
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS attention_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    state TEXT NOT NULL,
                    duration_seconds REAL DEFAULT 0,
                    FOREIGN KEY (session_id) REFERENCES sessions(id)
                )
            """)

            # Update existing databases safely
            cursor.execute("PRAGMA table_info(sessions)")
            columns = [column["name"] for column in cursor.fetchall()]

            if "visitor_id" not in columns:
                cursor.execute("""
                    ALTER TABLE sessions
                    ADD COLUMN visitor_id TEXT
                """)

            connection.commit()

    def create_session(self, mode, start_time, visitor_id):

        with self.get_connection() as connection:

            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO sessions (
                    mode,
                    start_time,
                    visitor_id
                )
                VALUES (?, ?, ?)
            """, (mode, start_time, visitor_id))

            return cursor.lastrowid

    def end_session(self, session_id, end_time, duration_seconds):

        with self.get_connection() as connection:

            connection.execute("""
                UPDATE sessions
                SET end_time = ?, duration_seconds = ?
                WHERE id = ?
            """, (end_time, duration_seconds, session_id))

    def save_event(self, session_id, event):

        with self.get_connection() as connection:

            connection.execute("""
                INSERT INTO events (
                    session_id,
                    event_type,
                    timestamp,
                    duration_seconds
                )
                VALUES (?, ?, ?, ?)
            """, (
                session_id,
                event.get("event", event.get("event_type", "")),
                event.get("timestamp", ""),
                event.get("duration_seconds", 0)
            ))

    def save_events(self, session_id, events):

        if not events:
            return

        with self.get_connection() as connection:

            for event in events:

                connection.execute("""
                    INSERT INTO events (
                        session_id,
                        event_type,
                        timestamp,
                        duration_seconds
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    session_id,
                    event.get("event", event.get("event_type", "")),
                    event.get("timestamp", ""),
                    event.get("duration_seconds", 0)
                ))

    def save_attention_records(self, session_id, statistics):

        if not statistics:
            return

        with self.get_connection() as connection:

            for state, percentage in statistics.items():

                connection.execute("""
                    INSERT INTO attention_records (
                        session_id,
                        state,
                        duration_seconds
                    )
                    VALUES (?, ?, ?)
                """, (session_id, state, percentage))

    def get_sessions(self, visitor_id):

        with self.get_connection() as connection:

            rows = connection.execute("""
                SELECT * FROM sessions
                WHERE visitor_id = ?
                ORDER BY id DESC
            """, (visitor_id,)).fetchall()

            return [dict(row) for row in rows]

    def get_session_events(self, session_id):

        with self.get_connection() as connection:

            rows = connection.execute("""
                SELECT * FROM events
                WHERE session_id = ?
                ORDER BY id
            """, (session_id,)).fetchall()

            return [dict(row) for row in rows]

    def get_session_attention(self, session_id):

        with self.get_connection() as connection:

            rows = connection.execute("""
                SELECT * FROM attention_records
                WHERE session_id = ?
                ORDER BY id
            """, (session_id,)).fetchall()

            return [dict(row) for row in rows]
