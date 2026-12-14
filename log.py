# Logs every action in a game to a SQLite database

import sqlite3
import os
import json
from datetime import datetime, timezone

DB_PATH = os.environ.get("GAME_LOG_DB", "games.db")


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            step TEXT NOT NULL,
            choice TEXT NOT NULL
        )
        """
    )
    return conn


def log_event(session_id, step, choice):
    if session_id is None:
        return

    # Store lists and dicts as JSON text
    if not isinstance(choice, str):
        choice = json.dumps(choice, ensure_ascii=False)

    # Logging should never crash the game
    try:
        conn = _connect()
        with conn:
            conn.execute(
                "INSERT INTO events (session_id, timestamp, step, choice) "
                "VALUES (?, ?, ?, ?)",
                (
                    session_id,
                    datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    step,
                    choice
                )
            )
        conn.close()
    except sqlite3.Error:
        pass


def all_events():
    try:
        conn = _connect()
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT session_id, timestamp, step, choice "
            "FROM events ORDER BY id"
        ).fetchall()
        conn.close()
        return [dict(row) for row in rows]
    except sqlite3.Error:
        return []
