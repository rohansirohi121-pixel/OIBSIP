"""
database.py
------------
SQLite persistence layer for the chat server: user accounts, rooms, and
message history.

SECURITY NOTE: passwords are hashed with SHA-256 + per-user salt before
storage. Messages themselves are stored in PLAIN TEXT (not encrypted) -
see README.md for full transparency on what is/isn't protected.
"""

import sqlite3
import hashlib
import os
import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "chat.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_name TEXT NOT NULL,
            username TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

    # Ensure a default room always exists
    get_or_create_room("general")


def _hash_password(password: str, salt: str) -> str:
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def create_user(username: str, password: str) -> tuple[bool, str]:
    """Returns (success, message)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE username = ?", (username,))
    if cur.fetchone():
        conn.close()
        return False, "Username already taken."

    salt = os.urandom(16).hex()
    password_hash = _hash_password(password, salt)
    cur.execute("INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
                (username, password_hash, salt))
    conn.commit()
    conn.close()
    return True, "Account created."


def verify_user(username: str, password: str) -> tuple[bool, str]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT password_hash, salt FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()

    if not row:
        return False, "No such user. Please register first."

    expected_hash = _hash_password(password, row["salt"])
    if expected_hash == row["password_hash"]:
        return True, "Login successful."
    return False, "Incorrect password."


def get_or_create_room(room_name: str) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO rooms (name) VALUES (?)", (room_name,))
    conn.commit()
    conn.close()


def list_rooms() -> list[str]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT name FROM rooms ORDER BY name")
    rooms = [row["name"] for row in cur.fetchall()]
    conn.close()
    return rooms


def save_message(room_name: str, username: str, content: str) -> str:
    timestamp = datetime.datetime.now().strftime("%H:%M")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO messages (room_name, username, content, timestamp) VALUES (?, ?, ?, ?)",
                (room_name, username, content, timestamp))
    conn.commit()
    conn.close()
    return timestamp


def get_room_history(room_name: str, limit: int = 50) -> list[dict]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT username, content, timestamp FROM messages
        WHERE room_name = ? ORDER BY id DESC LIMIT ?
    """, (room_name, limit))
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return list(reversed(rows))  # chronological order
