import sqlite3
import json
import os
from datetime import datetime

DB_PATH = 'tasks.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            status TEXT DEFAULT 'todo',
            created_at TEXT,
            predicted_time REAL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER,
            start_time TEXT,
            end_time TEXT,
            duration REAL,
            focus_level INTEGER,
            FOREIGN KEY(task_id) REFERENCES tasks(id)
        )
    ''')
    conn.commit()
    conn.close()

def add_task(title, predicted_time):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    created_at = datetime.now().isoformat()
    c.execute('INSERT INTO tasks (title, status, created_at, predicted_time) VALUES (?, ?, ?, ?)', 
              (title, 'todo', created_at, predicted_time))
    task_id = c.lastrowid
    conn.commit()
    conn.close()
    return task_id

def get_tasks():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM tasks ORDER BY id DESC')
    rows = c.fetchall()
    tasks = [dict(row) for row in rows]
    conn.close()
    return tasks

def update_task_status(task_id, status):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('UPDATE tasks SET status = ? WHERE id = ?', (status, task_id))
    conn.commit()
    conn.close()

def delete_task(task_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Delete logs first (foreign key conceptual, though sqlite enforces only if enabled)
    c.execute('DELETE FROM logs WHERE task_id = ?', (task_id,))
    c.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()

def log_attempt(task_id, start_time, end_time, duration, focus_level):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO logs (task_id, start_time, end_time, duration, focus_level)
        VALUES (?, ?, ?, ?, ?)
    ''', (task_id, start_time, end_time, duration, focus_level))
    conn.commit()
    conn.close()

def get_all_logs():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    # Join with tasks to get titles for training
    c.execute('''
        SELECT t.title, l.duration, l.focus_level 
        FROM logs l
        JOIN tasks t ON l.task_id = t.id
    ''')
    rows = c.fetchall()
    data = [dict(row) for row in rows]
    conn.close()
    return data

if __name__ == '__main__':
    init_db()
