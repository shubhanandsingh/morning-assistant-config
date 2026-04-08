"""
database.py — SQLite storage
Tasks, messages, daily summaries
"""
import sqlite3
import os
from datetime import datetime, date, timedelta


class DatabaseManager:
    def __init__(self):
        db_dir = os.path.expanduser("~/.morning_assistant")
        os.makedirs(db_dir, exist_ok=True)
        self.db_path = os.path.join(db_dir, "assistant.db")
        self.init_database()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_database(self):
        conn = self.get_connection()
        c    = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                date       TEXT NOT NULL,
                time       TEXT NOT NULL,
                user_msg   TEXT NOT NULL,
                bot_reply  TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""")
        c.execute("""
            CREATE TABLE IF NOT EXISTS daily_summaries (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                date        TEXT UNIQUE NOT NULL,
                morning_msg TEXT,
                evening_msg TEXT,
                summary     TEXT,
                created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""")
        c.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                date       TEXT NOT NULL,
                task_text  TEXT NOT NULL,
                is_done    INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                done_at    TIMESTAMP
            )""")
        conn.commit()
        conn.close()

    def save_message(self, user_msg, bot_reply):
        now = datetime.now()
        conn = self.get_connection()
        conn.cursor().execute(
            "INSERT INTO messages (date,time,user_msg,bot_reply) VALUES (?,?,?,?)",
            (now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S"),
             user_msg, bot_reply)
        )
        conn.commit()
        conn.close()

    def get_recent_log(self, days=5):
        since = (date.today() - timedelta(days=days)).strftime("%Y-%m-%d")
        conn  = self.get_connection()
        rows  = conn.cursor().execute(
            "SELECT date,time,user_msg,bot_reply FROM messages "
            "WHERE date>=? ORDER BY created_at DESC LIMIT 20",
            (since,)
        ).fetchall()
        conn.close()
        return rows

    def save_evening_summary(self, summary_text):
        today = date.today().strftime("%Y-%m-%d")
        conn  = self.get_connection()
        conn.cursor().execute("""
            INSERT INTO daily_summaries (date, evening_msg, summary)
            VALUES (?,?,?)
            ON CONFLICT(date) DO UPDATE SET
                evening_msg=excluded.evening_msg,
                summary=excluded.summary
        """, (today, summary_text, summary_text))
        conn.commit()
        conn.close()

    def get_yesterday_summary(self):
        yesterday = (date.today()-timedelta(days=1)).strftime("%Y-%m-%d")
        conn  = self.get_connection()
        row   = conn.cursor().execute(
            "SELECT summary,evening_msg FROM daily_summaries WHERE date=?",
            (yesterday,)
        ).fetchone()
        conn.close()
        if row:
            return row[0] or row[1]
        conn2 = self.get_connection()
        msgs  = conn2.cursor().execute(
            "SELECT user_msg FROM messages WHERE date=? LIMIT 5",
            (yesterday,)
        ).fetchall()
        conn2.close()
        if msgs:
            s = f"Yesterday ({yesterday}):\n"
            for (m,) in msgs:
                s += f"- {m[:80]}\n"
            return s
        return None

    def add_task(self, task_text):
        today = date.today().strftime("%Y-%m-%d")
        conn  = self.get_connection()
        conn.cursor().execute(
            "INSERT INTO tasks (date,task_text) VALUES (?,?)",
            (today, task_text)
        )
        conn.commit()
        conn.close()

    def get_today_tasks(self):
        tasks = self.get_today_tasks_list()
        if not tasks:
            return "No tasks scheduled for today."
        result = "Today's tasks:\n"
        for _, text, done in tasks:
            status = "DONE" if done else "PENDING"
            result += f"  {status}: {text}\n"
        return result

    def get_today_tasks_list(self):
        today = date.today().strftime("%Y-%m-%d")
        conn  = self.get_connection()
        rows  = conn.cursor().execute(
            "SELECT id,task_text,is_done FROM tasks "
            "WHERE date=? ORDER BY created_at",
            (today,)
        ).fetchall()
        conn.close()
        return rows

    def toggle_task(self, task_id, mark_done):
        done_at = datetime.now().isoformat() if mark_done else None
        conn    = self.get_connection()
        conn.cursor().execute(
            "UPDATE tasks SET is_done=?,done_at=? WHERE id=?",
            (1 if mark_done else 0, done_at, task_id)
        )
        conn.commit()
        conn.close()

    def delete_task(self, task_id):
        conn = self.get_connection()
        conn.cursor().execute("DELETE FROM tasks WHERE id=?", (task_id,))
        conn.commit()
        conn.close()

    def clear_today_tasks(self):
        today = date.today().strftime("%Y-%m-%d")
        conn  = self.get_connection()
        conn.cursor().execute(
            "DELETE FROM tasks WHERE date=?", (today,))
        conn.commit()
        conn.close()
