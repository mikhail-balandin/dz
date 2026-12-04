import secrets
import sqlite3
import string
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ALPHABET = string.ascii_letters + string.digits


class URLRepository:
    def __init__(self, database_path: Path, short_id_length: int = 8) -> None:
        if short_id_length < 4:
            raise ValueError("Длина короткого идентификатора должна быть не меньше 4")
        self.database_path = database_path
        self.short_id_length = short_id_length

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS urls (
                    short_id TEXT PRIMARY KEY,
                    original_url TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    click_count INTEGER NOT NULL DEFAULT 0
                )
                """
            )

    def create(self, original_url: str) -> dict[str, Any]:
        timestamp = datetime.now(timezone.utc).isoformat()
        for _ in range(10):
            short_id = self._generate_short_id()
            try:
                with self._connect() as connection:
                    connection.execute(
                        """
                        INSERT INTO urls (short_id, original_url, created_at)
                        VALUES (?, ?, ?)
                        """,
                        (short_id, original_url, timestamp),
                    )
                return self.get(short_id)
            except sqlite3.IntegrityError:
                continue
        raise RuntimeError("Не удалось сгенерировать уникальный идентификатор")

    def get(self, short_id: str) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM urls WHERE short_id = ?", (short_id,)
            ).fetchone()
        return dict(row) if row else None

    def register_visit(self, short_id: str) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                UPDATE urls
                SET click_count = click_count + 1
                WHERE short_id = ?
                RETURNING *
                """,
                (short_id,),
            ).fetchone()
        return dict(row) if row else None

    def _generate_short_id(self) -> str:
        return "".join(secrets.choice(ALPHABET) for _ in range(self.short_id_length))
