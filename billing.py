
from database import connect
from datetime import datetime


def init_billing():
    with connect() as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS credit_transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount INTEGER NOT NULL,
                transaction_type TEXT NOT NULL,
                description TEXT,
                reference_id TEXT,
                created_at TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                plan_code TEXT NOT NULL,
                status TEXT NOT NULL,
                starts_at TEXT NOT NULL,
                expires_at TEXT NOT NULL
            )
        """)


def grant_credits(user_id, amount, description="Admin grant"):
    if amount <= 0:
        return False

    with connect() as db:
        db.execute("BEGIN IMMEDIATE")

        result = db.execute(
            "UPDATE users SET credits = credits + ? WHERE user_id = ?",
            (amount, user_id)
        )

        if result.rowcount != 1:
            db.rollback()
            return False

        db.execute("""
            INSERT INTO credit_transactions
            (user_id, amount, transaction_type, description, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            amount,
            "credit",
            description,
            datetime.now().isoformat()
        ))

    return True


def spend_credit(user_id, description="Video generation"):
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")

        result = db.execute("""
            UPDATE users
            SET credits = credits - 1
            WHERE user_id = ? AND credits > 0
        """, (user_id,))

        if result.rowcount != 1:
            db.rollback()
            return False

        db.execute("""
            INSERT INTO credit_transactions
            (user_id, amount, transaction_type, description, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            -1,
            "usage",
            description,
            datetime.now().isoformat()
        ))

    return True

def refund_credit(user_id, description="Failed video refund", reference_id=None):
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")

        # Prevent duplicate refunds
        if reference_id:
            existing = db.execute("""
                SELECT id FROM credit_transactions
                WHERE reference_id = ?
                AND transaction_type = 'refund'
            """, (reference_id,)).fetchone()

            if existing:
                db.rollback()
                return False

        result = db.execute("""
            UPDATE users
            SET credits = credits + 1
            WHERE user_id = ?
        """, (user_id,))

        if result.rowcount != 1:
            db.rollback()
            return False

        db.execute("""
            INSERT INTO credit_transactions
            (user_id, amount, transaction_type, description,
             reference_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            1,
            "refund",
            description,
            reference_id,
            datetime.now().isoformat()
        ))

    return True
def get_credit_history(user_id, limit=10):
    with connect() as db:
        rows = db.execute("""
            SELECT amount, transaction_type, description, created_at
            FROM credit_transactions
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (user_id, limit)).fetchall()

    return rows
