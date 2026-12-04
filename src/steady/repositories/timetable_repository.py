from __future__ import annotations

from datetime import time, datetime, timezone
from typing import Any

from steady.database import Database


class TimetableRepository:
    """Persistence for independent named weekly timetables."""

    def __init__(self, database: Database) -> None:
        self.database = database

    @staticmethod
    def _normalise_time(value: time | str) -> str:
        text = value.strftime("%H:%M") if isinstance(value, time) else str(value)
        return time.fromisoformat(text).strftime("%H:%M")

    @staticmethod
    def _utc_now() -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

    @staticmethod
    def _normalise_weekday(value: int) -> int:
        weekday = int(value)
        if weekday < 0 or weekday > 6:
            raise ValueError("Weekday must be between Monday (0) and Sunday (6).")
        return weekday

    def list_timetables(self) -> list[dict[str, Any]]:
        return [dict(r) for r in self.database.fetch_all(
            "SELECT id, name, slots_json, created_at FROM timetables ORDER BY id"
        )]

    def create_timetable(self, name: str, slots_json: str = "[]") -> int:
        clean = str(name).strip()
        if not clean or len(clean) > 80:
            raise ValueError("Timetable names must contain 1–80 characters.")
        return self.database.execute(
            "INSERT INTO timetables(name, slots_json) VALUES (?, ?)",
            (clean, slots_json)
        )

    def rename_timetable(self, timetable_id: int, name: str) -> None:
        clean = str(name).strip()
        if not clean or len(clean) > 80:
            raise ValueError("Timetable names must contain 1–80 characters.")
        if int(timetable_id) == 1:
            # ID 1 is not guaranteed to be Default after all migrations;
            # the UI protects the currently named Default Timetable instead.
            pass
        self.database.execute(
            "UPDATE timetables SET name = ? WHERE id = ?",
            (clean, int(timetable_id))
        )

    def duplicate_timetable(self, timetable_id: int, name: str) -> int:
        source = self.database.fetch_all(
            "SELECT slots_json FROM timetables WHERE id = ?", (int(timetable_id),)
        )
        if not source:
            raise ValueError("The selected timetable no longer exists.")
        new_id = self.create_timetable(name, str(source[0]["slots_json"]))
        self.database.execute(
            """INSERT INTO timetable_entries
               (timetable_id, weekday, start_time, title, notes, created_at, updated_at)
               SELECT ?, weekday, start_time, title, notes, created_at, updated_at
               FROM timetable_entries WHERE timetable_id = ?""",
            (new_id, int(timetable_id))
        )
        return new_id

    def delete_timetable(self, timetable_id: int) -> None:
        rows = self.database.fetch_all(
            "SELECT name FROM timetables WHERE id = ?", (int(timetable_id),)
        )
        if not rows:
            return
        if rows[0]["name"] == "Default Timetable":
            raise ValueError("The Default Timetable cannot be deleted.")
        if len(self.list_timetables()) <= 1:
            raise ValueError("At least one timetable must remain.")
        self.database.execute(
            "DELETE FROM timetables WHERE id = ?", (int(timetable_id),)
        )

    def get_slots_json(self, timetable_id: int) -> str:
        rows = self.database.fetch_all(
            "SELECT slots_json FROM timetables WHERE id = ?", (int(timetable_id),)
        )
        return str(rows[0]["slots_json"]) if rows else "[]"

    def set_slots_json(self, timetable_id: int, slots_json: str) -> None:
        self.database.execute(
            "UPDATE timetables SET slots_json = ? WHERE id = ?",
            (slots_json, int(timetable_id))
        )

    def list_entries(self, timetable_id: int = 1) -> list[dict[str, Any]]:
        rows = self.database.fetch_all(
            """SELECT id, timetable_id, weekday, start_time, title, notes, created_at, updated_at
               FROM timetable_entries
               WHERE timetable_id = ?
               ORDER BY weekday, start_time, id""",
            (int(timetable_id),)
        )
        return [dict(row) for row in rows]

    def get_slot(
        self, weekday: int, start_time: time | str, timetable_id: int = 1
    ) -> dict[str, Any] | None:
        day = self._normalise_weekday(weekday)
        slot = self._normalise_time(start_time)
        rows = self.database.fetch_all(
            """SELECT id, timetable_id, weekday, start_time, title, notes, created_at, updated_at
               FROM timetable_entries
               WHERE timetable_id = ? AND weekday = ? AND start_time = ?""",
            (int(timetable_id), day, slot),
        )
        return dict(rows[0]) if rows else None

    def save_slot(
        self, *, weekday: int, start_time: time | str, title: str,
        notes: str = "", timetable_id: int = 1,
    ) -> int:
        day = self._normalise_weekday(weekday)
        slot = self._normalise_time(start_time)
        clean_title = str(title).strip()
        clean_notes = str(notes).strip()
        if not clean_title:
            raise ValueError("Add a task or activity name before saving this time slot.")
        if len(clean_title) > 120:
            raise ValueError("Timetable task names must be 120 characters or fewer.")
        if len(clean_notes) > 500:
            raise ValueError("Timetable notes must be 500 characters or fewer.")

        now = self._utc_now()
        return self.database.execute(
            """INSERT INTO timetable_entries
                   (timetable_id, weekday, start_time, title, notes, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(timetable_id, weekday, start_time) DO UPDATE SET
                   title = excluded.title,
                   notes = excluded.notes,
                   updated_at = excluded.updated_at""",
            (int(timetable_id), day, slot, clean_title, clean_notes, now, now),
        )

    def clear_slot(
        self, weekday: int, start_time: time | str, timetable_id: int = 1
    ) -> None:
        day = self._normalise_weekday(weekday)
        slot = self._normalise_time(start_time)
        self.database.execute(
            """DELETE FROM timetable_entries
               WHERE timetable_id = ? AND weekday = ? AND start_time = ?""",
            (int(timetable_id), day, slot),
        )
