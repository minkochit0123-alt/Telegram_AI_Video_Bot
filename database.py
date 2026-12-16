
import sqlite3
from datetime import datetime

DB_NAME = "bot_data.db"

def connect():
    return sqlite3.connect(DB_NAME)

def init_db():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                credits INTEGER DEFAULT 10,
                joined_at TEXT
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                template TEXT,
                status TEXT,
                created_at TEXT
            )
        """)

def register_user(user_id, username):
    with connect() as db:
        db.execute("""
            INSERT OR IGNORE INTO users
            (user_id, username, credits, joined_at)
            VALUES (?, ?, 10, ?)
        """, (user_id, username or "", datetime.now().isoformat()))

def get_balance(user_id):
    with connect() as db:
        result = db.execute(
            "SELECT credits FROM users WHERE user_id = ?",
            (user_id,)
        ).fetchone()
        return result[0] if result else 0

def add_credits(user_id, amount):
    if amount <= 0:
        return False

    with connect() as db:
        result = db.execute(
            "UPDATE users SET credits = credits + ? WHERE user_id = ?",
            (amount, user_id)
        )
        return result.rowcount > 0

def use_credit(user_id):
    with connect() as db:
        result = db.execute("""
            UPDATE users
            SET credits = credits - 1
            WHERE user_id = ? AND credits > 0
        """, (user_id,))
        return result.rowcount > 0

def save_job(user_id, template, status="demo"):
    with connect() as db:
        db.execute("""
            INSERT INTO jobs (user_id, template, status, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            user_id,
            template,
            status,
            datetime.now().isoformat()
        ))

def get_stats():
    with connect() as db:
        users = db.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        jobs = db.execute(
            "SELECT COUNT(*) FROM jobs"
        ).fetchone()[0]

        credits = db.execute(
            "SELECT COALESCE(SUM(credits), 0) FROM users"
        ).fetchone()[0]

        return users, jobs, credits

def get_user_jobs(user_id, limit=10):
    with connect() as db:
        rows = db.execute("""
            SELECT id, template, status, created_at
            FROM jobs
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (user_id, limit)).fetchall()

    return rows
def get_all_users(limit=50):
    with connect() as db:
        rows = db.execute("""
            SELECT user_id, username, credits, joined_at
            FROM users
            ORDER BY joined_at DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return rows
def get_user_info(user_id):
    with connect() as db:
        row = db.execute("""
            SELECT user_id, username, credits, joined_at
            FROM users
            WHERE user_id = ?
        """, (user_id,)).fetchone()

    return row
