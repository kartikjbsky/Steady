from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

SCHEMA_VERSION = 7
SCHEMA_PATH = Path(__file__).with_name("schema.sql")

DEFAULT_MISS_REASONS = (
    ("low_energy", "Low energy", 10),
    ("ran_out_of_time", "Ran out of time", 20),
    ("got_distracted", "Got distracted", 30),
    ("forgot", "Forgot about it", 40),
    ("task_too_large", "The task felt too large", 50),
    ("unexpected_event", "Something unexpected came up", 60),
    ("unclear_next_step", "I was unsure how to start", 70),
    ("other", "Something else", 80),
)

DEFAULT_HABITS = (
    ("Morning exercise", "A little movement counts.", "1111111", 10),
    ("Meditation", "Even a short pause is useful.", "1111111", 20),
)


class Database:
    """Small SQLite database manager with per-connection safety settings."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=10.0)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 10000")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        """Create the current schema or migrate older databases in place."""
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        with self.connect() as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            current_version = int(connection.execute("PRAGMA user_version").fetchone()[0])
            if current_version > SCHEMA_VERSION:
                raise RuntimeError(
                    f"Database schema version {current_version} is newer than "
                    f"this application supports ({SCHEMA_VERSION}). Update Steady."
                )

            if current_version == 0:
                connection.executescript(schema)
                connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
            else:
                if current_version == 1:
                    # v1 -> v2: distinguish focus sessions from break sessions.
                    columns = {
                        row["name"]
                        for row in connection.execute("PRAGMA table_info(focus_sessions)").fetchall()
                    }
                    if "session_type" not in columns:
                        connection.execute(
                            """ALTER TABLE focus_sessions
                               ADD COLUMN session_type TEXT NOT NULL DEFAULT 'focus'
                               CHECK (session_type IN ('focus', 'short_break', 'long_break'))"""
                        )
                    current_version = 2
                    connection.execute("PRAGMA user_version = 2")

                if current_version == 2:
                    # v2 -> v3: add custom-habit management fields without
                    # replacing the habits table or losing existing check-ins.
                    columns = {
                        row["name"]
                        for row in connection.execute("PRAGMA table_info(habits)").fetchall()
                    }
                    additions = (
                        ("category", "TEXT NOT NULL DEFAULT 'other'"),
                        ("start_date", "TEXT NOT NULL DEFAULT '1970-01-01'"),
                        ("reminder_enabled", "INTEGER NOT NULL DEFAULT 0"),
                        ("reminder_time", "TEXT"),
                        ("reminder_last_fired_date", "TEXT"),
                        ("archived_at", "TEXT"),
                    )
                    for column, definition in additions:
                        if column not in columns:
                            connection.execute(
                                f"ALTER TABLE habits ADD COLUMN {column} {definition}"
                            )
                    connection.execute(
                        """CREATE INDEX IF NOT EXISTS idx_habits_reminder
                           ON habits(is_active, reminder_enabled, reminder_time)"""
                    )
                    connection.execute("PRAGMA user_version = 3")
                    current_version = 3

                if current_version == 3:
                    # v3 -> v4: add a separate one-off to-do checklist. This is
                    # independent of dated Daily Plan tasks and keeps existing data intact.
                    connection.execute(
                        """CREATE TABLE IF NOT EXISTS todo_items (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            title TEXT NOT NULL CHECK (length(trim(title)) > 0),
                            deadline_date TEXT NOT NULL
                                CHECK (date(deadline_date) IS NOT NULL AND date(deadline_date) = deadline_date),
                            is_completed INTEGER NOT NULL DEFAULT 0 CHECK (is_completed IN (0, 1)),
                            notification_enabled INTEGER NOT NULL DEFAULT 1
                                CHECK (notification_enabled IN (0, 1)),
                            notification_time TEXT NOT NULL DEFAULT '09:00'
                                CHECK (time(notification_time) IS NOT NULL),
                            notified_at TEXT,
                            created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
                            updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
                        )"""
                    )
                    connection.execute(
                        """CREATE INDEX IF NOT EXISTS idx_todo_items_deadline
                           ON todo_items(is_completed, deadline_date, notification_enabled, notification_time)"""
                    )
                    connection.execute("PRAGMA user_version = 4")
                    current_version = 4

                if current_version == 4:
                    # v4 -> v5: add the user's recurring Monday-to-Sunday timetable.
                    # Empty cells are implicit; only populated weekly blocks are stored.
                    connection.execute(
                        """CREATE TABLE IF NOT EXISTS timetable_entries (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            weekday INTEGER NOT NULL CHECK (weekday BETWEEN 0 AND 6),
                            start_time TEXT NOT NULL CHECK (time(start_time) IS NOT NULL),
                            title TEXT NOT NULL CHECK (length(trim(title)) BETWEEN 1 AND 120),
                            notes TEXT NOT NULL DEFAULT '' CHECK (length(notes) <= 500),
                            created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
                            updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
                            UNIQUE (weekday, start_time)
                        )"""
                    )
                    connection.execute(
                        """CREATE INDEX IF NOT EXISTS idx_timetable_entries_weekday_time
                           ON timetable_entries(weekday, start_time)"""
                    )
                    connection.execute("PRAGMA user_version = 5")
                    current_version = 5

                if current_version == 5:
                    # v5 -> v6: Spark Space image and quote storage.
                    connection.execute(
                        "CREATE TABLE IF NOT EXISTS spark_images ("
                        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                        "filename TEXT NOT NULL UNIQUE, "
                        "created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))"
                        ")"
                    )
                    connection.execute(
                        "CREATE TABLE IF NOT EXISTS spark_quotes ("
                        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                        "text TEXT NOT NULL CHECK (length(trim(text)) BETWEEN 1 AND 2000), "
                        "created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))"
                        ")"
                    )
                    connection.execute("PRAGMA user_version = 6")
                    current_version = 6


                if current_version == 6:
                    # v6 -> v7: support independent named timetables.
                    connection.execute(
                        """CREATE TABLE IF NOT EXISTS timetables (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            name TEXT NOT NULL UNIQUE COLLATE NOCASE,
                            slots_json TEXT NOT NULL DEFAULT '[]',
                            created_at TEXT NOT NULL DEFAULT
                                (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
                        )"""
                    )

                    legacy_slots = connection.execute(
                        "SELECT setting_value FROM app_settings "
                        "WHERE setting_key = 'timetable_custom_slots'"
                    ).fetchone()
                    slots_json = legacy_slots["setting_value"] if legacy_slots else '[]'

                    connection.execute(
                        "INSERT OR IGNORE INTO timetables(name, slots_json) VALUES (?, ?)",
                        ("Default Timetable", slots_json)
                    )
                    default_id = connection.execute(
                        "SELECT id FROM timetables WHERE name = ?",
                        ("Default Timetable",)
                    ).fetchone()["id"]

                    connection.execute(
                        """CREATE TABLE timetable_entries_v7 (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            timetable_id INTEGER NOT NULL REFERENCES timetables(id)
                                ON DELETE CASCADE,
                            weekday INTEGER NOT NULL CHECK (weekday BETWEEN 0 AND 6),
                            start_time TEXT NOT NULL CHECK (time(start_time) IS NOT NULL),
                            title TEXT NOT NULL CHECK (length(trim(title)) BETWEEN 1 AND 120),
                            notes TEXT NOT NULL DEFAULT '' CHECK (length(notes) <= 500),
                            created_at TEXT NOT NULL DEFAULT
                                (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
                            updated_at TEXT NOT NULL DEFAULT
                                (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
                            UNIQUE (timetable_id, weekday, start_time)
                        )"""
                    )
                    connection.execute(
                        """INSERT INTO timetable_entries_v7
                           (id, timetable_id, weekday, start_time, title, notes,
                            created_at, updated_at)
                           SELECT id, ?, weekday, start_time, title, notes,
                                  created_at, updated_at
                           FROM timetable_entries""",
                        (default_id,)
                    )
                    connection.execute("DROP TABLE timetable_entries")
                    connection.execute(
                        "ALTER TABLE timetable_entries_v7 RENAME TO timetable_entries"
                    )
                    connection.execute(
                        """CREATE INDEX idx_timetable_entries_weekday_time
                           ON timetable_entries(timetable_id, weekday, start_time)"""
                    )
                    connection.execute(
                        """INSERT INTO app_settings(setting_key, setting_value)
                           VALUES ('active_timetable_id', ?)
                           ON CONFLICT(setting_key) DO NOTHING""",
                        (str(default_id),)
                    )
                    connection.execute("PRAGMA user_version = 7")
                    current_version = 7

            self._seed_defaults(connection)

            # Ensure every installation has a default timetable.
            connection.execute(
                """INSERT INTO timetables(name, slots_json)
                   SELECT 'Default Timetable', '[]'
                   WHERE NOT EXISTS (
                       SELECT 1 FROM timetables WHERE name = 'Default Timetable'
                   )"""
            )
            default_timetable = connection.execute(
                "SELECT id FROM timetables WHERE name = 'Default Timetable'"
            ).fetchone()
            connection.execute(
                """INSERT INTO app_settings(setting_key, setting_value)
                   VALUES ('active_timetable_id', ?)
                   ON CONFLICT(setting_key) DO NOTHING""",
                (str(default_timetable["id"]),)
            )

    @staticmethod
    def _seed_defaults(connection: sqlite3.Connection) -> None:
        connection.executemany(
            """INSERT INTO miss_reasons(code, label, sort_order)
               VALUES (?, ?, ?)
               ON CONFLICT(code) DO NOTHING""",
            DEFAULT_MISS_REASONS,
        )
        # Seed built-in habits only once. If a user later archives and
        # permanently deletes one, it must not silently reappear at next launch.
        seeded = connection.execute(
            "SELECT setting_value FROM app_settings WHERE setting_key = ?",
            ("default_habits_seeded_v1",),
        ).fetchone()
        if seeded is None:
            connection.executemany(
                """INSERT INTO habits(name, description, weekday_mask, is_builtin, sort_order)
                   VALUES (?, ?, ?, 1, ?)
                   ON CONFLICT(name) DO NOTHING""",
                DEFAULT_HABITS,
            )
            connection.execute(
                """INSERT INTO app_settings(setting_key, setting_value)
                   VALUES ('default_habits_seeded_v1', '1')
                   ON CONFLICT(setting_key) DO NOTHING"""
            )

    def fetch_all(self, query: str, parameters: tuple = ()) -> list[sqlite3.Row]:
        with self.connect() as connection:
            return list(connection.execute(query, parameters).fetchall())

    def execute(self, query: str, parameters: tuple = ()) -> int:
        """Execute a write query and return its last inserted row ID (if any)."""
        with self.connect() as connection:
            cursor = connection.execute(query, parameters)
            return int(cursor.lastrowid or 0)
