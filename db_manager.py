import sqlite3
import pandas as pd
from datetime import datetime

DB_FILE = 'schedule.db'

def create_connection():
    """Create a database connection to the SQLite database specified by DB_FILE."""
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE)
    except sqlite3.Error as e:
        print(e)
    return conn

def init_db():
    """Initialize the database table."""
    conn = create_connection()
    if conn is not None:
        try:
            c = conn.cursor()
            c.execute("""
                CREATE TABLE IF NOT EXISTS schedules (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    date TEXT NOT NULL,
                    time TEXT NOT NULL,
                    importance TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            conn.commit()
        except sqlite3.Error as e:
            print(e)
        finally:
            conn.close()

def add_schedule(title, date, time, importance):
    """Add a new schedule to the database."""
    conn = create_connection()
    if conn is not None:
        sql = '''INSERT INTO schedules(title, date, time, importance)
                 VALUES(?,?,?,?)'''
        cur = conn.cursor()
        cur.execute(sql, (title, str(date), str(time), importance))
        conn.commit()
        conn.close()

def get_schedules():
    """Retrieve all schedules from the database."""
    conn = create_connection()
    if conn is not None:
        # Using pandas for easier dataframe handling in Streamlit
        df = pd.read_sql_query("SELECT * FROM schedules ORDER BY date, time", conn)
        conn.close()
        return df
    return pd.DataFrame()

def delete_schedule(id):
    """Delete a schedule by schedule id."""
    conn = create_connection()
    if conn is not None:
        sql = 'DELETE FROM schedules WHERE id=?'
        cur = conn.cursor()
        cur.execute(sql, (id,))
        conn.commit()
        conn.close()

def update_schedule(id, title, date, time, importance):
    """Update a schedule details."""
    conn = create_connection()
    if conn is not None:
        sql = ''' UPDATE schedules
                  SET title = ?,
                      date = ?,
                      time = ?,
                      importance = ?
                  WHERE id = ?'''
        cur = conn.cursor()
        cur.execute(sql, (title, str(date), str(time), importance, id))
        conn.commit()
        conn.close()
