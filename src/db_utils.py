"""SQLite persistence layer for users, profiles, and BMI history."""

import os
import sqlite3
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database")
DB_PATH = os.path.join(DB_DIR, "users.db")


def get_connection():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS profiles (
            user_id INTEGER PRIMARY KEY,
            age INTEGER,
            gender TEXT,
            height_cm REAL,
            weight_kg REAL,
            activity_level TEXT,
            current_bmi REAL,
            goal_type TEXT,
            target_bmi REAL,
            target_weight_kg REAL,
            daily_calorie_target REAL,
            updated_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS history (
            entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            weight_kg REAL,
            bmi REAL,
            notes TEXT,
            FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
        )
        """
    )
    conn.commit()
    conn.close()


def now_iso():
    return datetime.now().isoformat(timespec="seconds")


# ---------- users ----------

def create_user(username, email, password_hash):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
        (username, email, password_hash, now_iso()),
    )
    user_id = cur.lastrowid
    conn.commit()
    conn.close()
    return user_id


def get_user_by_username(username):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return dict(row) if row else None


def username_exists(username):
    return get_user_by_username(username) is not None


def email_exists(email):
    conn = get_connection()
    row = conn.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return row is not None


# ---------- profiles ----------

def upsert_profile(user_id, **fields):
    conn = get_connection()
    cur = conn.cursor()
    existing = cur.execute("SELECT user_id FROM profiles WHERE user_id = ?", (user_id,)).fetchone()
    fields["updated_at"] = now_iso()
    if existing:
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        cur.execute(
            f"UPDATE profiles SET {set_clause} WHERE user_id = ?",
            (*fields.values(), user_id),
        )
    else:
        cols = ", ".join(["user_id", *fields.keys()])
        placeholders = ", ".join(["?"] * (len(fields) + 1))
        cur.execute(
            f"INSERT INTO profiles ({cols}) VALUES ({placeholders})",
            (user_id, *fields.values()),
        )
    conn.commit()
    conn.close()


def get_profile(user_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM profiles WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ---------- history ----------

def add_history_entry(user_id, date, weight_kg, bmi, notes=""):
    conn = get_connection()
    conn.execute(
        "INSERT INTO history (user_id, date, weight_kg, bmi, notes) VALUES (?, ?, ?, ?, ?)",
        (user_id, date, weight_kg, bmi, notes),
    )
    conn.commit()
    conn.close()


def get_history(user_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM history WHERE user_id = ? ORDER BY date ASC", (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
