"""SQLite 数据库初始化与操作"""
import os
import sqlite3
from typing import Optional


# 数据库文件存放在用户 AppData 目录下
DB_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "TaskToDoManager")
DB_PATH = os.path.join(DB_DIR, "data.db")


def get_connection() -> sqlite3.Connection:
    """获取数据库连接"""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """初始化数据库表结构"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'work',
            priority TEXT NOT NULL DEFAULT 'medium',
            status TEXT NOT NULL DEFAULT 'pending',
            due_date TEXT DEFAULT '',
            reminder_enabled INTEGER DEFAULT 0,
            reminder_time TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            is_complex INTEGER DEFAULT 0,
            recurrence TEXT DEFAULT '',
            recurrence_end_date TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            completed_at TEXT DEFAULT ''
        )
    """)

    # 兼容旧表：尝试新增列
    try:
        cursor.execute("ALTER TABLE tasks ADD COLUMN recurrence TEXT DEFAULT ''")
    except:
        pass
    try:
        cursor.execute("ALTER TABLE tasks ADD COLUMN recurrence_end_date TEXT DEFAULT ''")
    except:
        pass

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS timeline_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            log_type TEXT NOT NULL DEFAULT 'progress',
            created_at TEXT NOT NULL,
            FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()
