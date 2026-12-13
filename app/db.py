"""SQLite persistence layer for the Mini Ticket Tracker."""
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with _connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'medium',
                status TEXT NOT NULL DEFAULT 'open',
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()


def create_ticket(db_path: Path, title: str, description: str = "",
                  priority: str = "medium") -> dict[str, Any]:
    created_at = datetime.now(UTC).isoformat()
    with _connect(db_path) as conn:
        cursor = conn.execute(
            """INSERT INTO tickets (title, description, priority, status, created_at)
               VALUES (?, ?, ?, 'open', ?)""",
            (title.strip(), description.strip(), priority, created_at),
        )
        ticket_id = cursor.lastrowid
        conn.commit()
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return dict(row)


def list_tickets(db_path: Path, priority: str | None = None,
                 status: str | None = None) -> list[dict[str, Any]]:
    query = "SELECT * FROM tickets WHERE 1=1"
    params: list[str] = []
    if priority is not None:
        query += " AND priority = ?"
        params.append(priority)
    if status is not None:
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY id DESC"
    with _connect(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def get_ticket(db_path: Path, ticket_id: int) -> dict[str, Any] | None:
    with _connect(db_path) as conn:
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    return dict(row) if row is not None else None


def update_ticket(db_path: Path, ticket_id: int, status: str | None = None,
                  priority: str | None = None) -> dict[str, Any] | None:
    current = get_ticket(db_path, ticket_id)
    if current is None:
        return None
    new_status = status if status is not None else current["status"]
    new_priority = priority if priority is not None else current["priority"]
    with _connect(db_path) as conn:
        conn.execute(
            "UPDATE tickets SET status = ?, priority = ? WHERE id = ?",
            (new_status, new_priority, ticket_id),
        )
        conn.commit()
    return get_ticket(db_path, ticket_id)


def delete_ticket(db_path: Path, ticket_id: int) -> bool:
    with _connect(db_path) as conn:
        cursor = conn.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,))
        conn.commit()
    return cursor.rowcount > 0
