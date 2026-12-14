import os
import sqlite3

DB_PATH = os.environ.get("APP_DB", "data/prod.db")  # production by default


def connect(path=None):
    return sqlite3.connect(path or DB_PATH)


def add_user(con, fullname, email):
    cur = con.execute("INSERT INTO users (fullname, email) VALUES (?, ?)", (fullname, email))
    con.commit()
    return cur.lastrowid


def get_user(con, user_id):
    row = con.execute("SELECT id, fullname, email FROM users WHERE id = ?", (user_id,)).fetchone()
    return None if row is None else {"id": row[0], "fullname": row[1], "email": row[2]}
