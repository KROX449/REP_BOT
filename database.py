import sqlite3
import time

conn = sqlite3.connect("rep.db")
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER,
    username TEXT,
    name TEXT,
    rep INTEGER DEFAULT 0
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS votes (
    from_id INTEGER,
    to_user TEXT,
    time INTEGER
)
""")

conn.commit()


def get_user(username):
    c.execute("SELECT * FROM users WHERE username=?", (username,))
    return c.fetchone()


def add_user(user_id, username, name):
    c.execute("""
    INSERT OR IGNORE INTO users (user_id, username, name)
    VALUES (?, ?, ?)
    """, (user_id, username, name))
    conn.commit()


def update_rep(username, value):
    c.execute("UPDATE users SET rep = rep + ? WHERE username=?",
              (value, username))
    conn.commit()


def get_rep(username):
    c.execute("SELECT rep FROM users WHERE username=?", (username,))
    r = c.fetchone()
    return r[0] if r else 0


def last_vote(from_id, to_user):
    c.execute("""
    SELECT time FROM votes
    WHERE from_id=? AND to_user=?
    ORDER BY time DESC LIMIT 1
    """, (from_id, to_user))

    r = c.fetchone()
    return r[0] if r else None


def save_vote(from_id, to_user):
    t = int(time.time())
    c.execute("INSERT INTO votes VALUES (?, ?, ?)",
              (from_id, to_user, t))
    conn.commit()