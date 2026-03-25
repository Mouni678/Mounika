import sqlite3
import uuid
from typing import Generator

import app.config as config


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db() -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()


def init_db() -> None:
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS boards (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS columns (
            id       TEXT    PRIMARY KEY,
            board_id INTEGER NOT NULL REFERENCES boards(id),
            title    TEXT    NOT NULL,
            position INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS cards (
            id        TEXT    PRIMARY KEY,
            column_id TEXT    NOT NULL REFERENCES columns(id),
            title     TEXT    NOT NULL,
            details   TEXT    NOT NULL DEFAULT '',
            position  INTEGER NOT NULL
        );
    """)

    if not conn.execute(
        "SELECT 1 FROM users WHERE username = ?", (config.VALID_USERNAME,)
    ).fetchone():
        conn.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (config.VALID_USERNAME, config.VALID_PASSWORD),
        )
        conn.commit()

        user_id = conn.execute(
            "SELECT id FROM users WHERE username = ?", (config.VALID_USERNAME,)
        ).fetchone()["id"]
        conn.execute("INSERT INTO boards (user_id) VALUES (?)", (user_id,))
        conn.commit()

        board_id = conn.execute(
            "SELECT id FROM boards WHERE user_id = ?", (user_id,)
        ).fetchone()["id"]

        for pos, title in enumerate(["Backlog", "Discovery", "In Progress", "Review", "Done"]):
            conn.execute(
                "INSERT INTO columns (id, board_id, title, position) VALUES (?, ?, ?, ?)",
                (str(uuid.uuid4()), board_id, title, pos),
            )
        conn.commit()

    conn.close()
