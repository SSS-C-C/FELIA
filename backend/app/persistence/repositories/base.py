import sqlite3
from typing import Any


class BaseRepository:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def _insert(self, table: str, values: dict[str, Any]) -> None:
        columns = ", ".join(values.keys())
        placeholders = ", ".join("?" * len(values))
        sql = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        self._connection.execute(sql, tuple(values.values()))

    def _fetch_one(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Row | None:
        return self._connection.execute(sql, params).fetchone()

    def _fetch_all(self, sql: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        return self._connection.execute(sql, params).fetchall()