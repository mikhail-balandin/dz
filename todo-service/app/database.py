import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class TaskRepository:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    completed INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def create(self, title: str, description: str | None = None) -> dict[str, Any]:
        timestamp = self._timestamp()
        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO tasks (title, description, completed, created_at, updated_at)
                VALUES (?, ?, 0, ?, ?)
                """,
                (title, description, timestamp, timestamp),
            )
            task_id = cursor.lastrowid
        return self.get(task_id)

    def get(self, task_id: int) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM tasks WHERE id = ?", (task_id,)
            ).fetchone()
        return self._to_task(row) if row else None

    def list(self) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute("SELECT * FROM tasks ORDER BY id").fetchall()
        return [self._to_task(row) for row in rows]

    def update(self, task_id: int, **fields: Any) -> dict[str, Any] | None:
        if not fields:
            return self.get(task_id)

        fields["updated_at"] = self._timestamp()
        assignments = ", ".join(f"{field} = ?" for field in fields)
        values = list(fields.values())
        with self._connect() as connection:
            cursor = connection.execute(
                f"UPDATE tasks SET {assignments} WHERE id = ?",
                (*values, task_id),
            )
        if cursor.rowcount == 0:
            return None
        return self.get(task_id)

    def delete(self, task_id: int) -> bool:
        with self._connect() as connection:
            cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        return cursor.rowcount > 0

    @staticmethod
    def _timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _to_task(row: sqlite3.Row) -> dict[str, Any]:
        task = dict(row)
        task["completed"] = bool(task["completed"])
        return task
