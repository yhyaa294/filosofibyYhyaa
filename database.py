import sqlite3
from sqlite3 import Error
from datetime import datetime

DB_FILE = "personal_assistant.db"

def create_connection():
    """Create a database connection to a SQLite database."""
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE, check_same_thread=False)
        return conn
    except Error as e:
        print(e)
    return conn

def create_tables(conn):
    """Create tables for the database."""
    try:
        sql_create_schedules_table = """
        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            event_name TEXT NOT NULL,
            event_time DATETIME NOT NULL,
            is_reminded BOOLEAN NOT NULL DEFAULT 0
        );
        """

        sql_create_tasks_table = """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            task_name TEXT NOT NULL,
            due_date DATE,
            completed BOOLEAN NOT NULL DEFAULT 0,
            is_reminded BOOLEAN NOT NULL DEFAULT 0
        );
        """

        sql_create_finances_table = """
        CREATE TABLE IF NOT EXISTS finances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL, -- 'income' or 'expense'
            amount REAL NOT NULL,
            description TEXT,
            date DATE NOT NULL
        );
        """

        cursor = conn.cursor()
        cursor.execute(sql_create_schedules_table)
        cursor.execute(sql_create_tasks_table)
        cursor.execute(sql_create_finances_table)
        conn.commit()
    except Error as e:
        print(f"Error creating tables: {e}")

def add_schedule(user_id, event_name, event_time):
    """Add a new schedule to the schedules table."""
    conn = create_connection()
    sql = ''' INSERT INTO schedules(user_id,event_name,event_time)
              VALUES(?,?,?) '''
    try:
        cur = conn.cursor()
        cur.execute(sql, (user_id, event_name, event_time))
        conn.commit()
        return cur.lastrowid
    except Error as e:
        print(f"Error adding schedule: {e}")
        return None
    finally:
        if conn:
            conn.close()

def get_schedules(user_id):
    """Query all upcoming schedules for a given user."""
    conn = create_connection()
    try:
        cur = conn.cursor()
        # Select schedules that are in the future
        cur.execute("SELECT id, event_name, event_time FROM schedules WHERE user_id = ? AND event_time >= ? ORDER BY event_time ASC", (user_id, datetime.now()))
        rows = cur.fetchall()
        return rows
    except Error as e:
        print(f"Error getting schedules: {e}")
        return []
    finally:
        if conn:
            conn.close()


def add_task(user_id, task_name, due_date):
    """Add a new task."""
    conn = create_connection()
    sql = ''' INSERT INTO tasks(user_id,task_name,due_date)
              VALUES(?,?,?) '''
    try:
        cur = conn.cursor()
        cur.execute(sql, (user_id, task_name, due_date))
        conn.commit()
        return cur.lastrowid
    except Error as e:
        print(f"Error adding task: {e}")
        return None
    finally:
        if conn:
            conn.close()

def get_tasks(user_id):
    """Query all non-completed tasks for a given user."""
    conn = create_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, task_name, due_date FROM tasks WHERE user_id = ? AND completed = 0 ORDER BY due_date ASC", (user_id,))
        rows = cur.fetchall()
        return rows
    except Error as e:
        print(f"Error getting tasks: {e}")
        return []
    finally:
        if conn:
            conn.close()

def complete_task(task_id, user_id):
    """Mark a task as completed."""
    conn = create_connection()
    sql = 'UPDATE tasks SET completed = 1 WHERE id = ? AND user_id = ?'
    try:
        cur = conn.cursor()
        cur.execute(sql, (task_id, user_id))
        conn.commit()
        # Check if the update was successful
        return cur.rowcount > 0
    except Error as e:
        print(f"Error completing task: {e}")
        return False
    finally:
        if conn:
            conn.close()


def add_transaction(user_id, trans_type, amount, description):
    """Add a new financial transaction."""
    conn = create_connection()
    sql = ''' INSERT INTO finances(user_id,type,amount,description,date)
              VALUES(?,?,?,?,?) '''
    try:
        cur = conn.cursor()
        # Use current date for the transaction
        cur.execute(sql, (user_id, trans_type, amount, description, datetime.now().date()))
        conn.commit()
        return cur.lastrowid
    except Error as e:
        print(f"Error adding transaction: {e}")
        return None
    finally:
        if conn:
            conn.close()

def get_finances(user_id):
    """Query all financial records for a given user."""
    conn = create_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT type, amount, description, date FROM finances WHERE user_id = ? ORDER BY date DESC", (user_id,))
        rows = cur.fetchall()
        return rows
    except Error as e:
        print(f"Error getting finances: {e}")
        return []
    finally:
        if conn:
            conn.close()


def get_due_schedules():
    """Query all schedules that are due and not reminded."""
    conn = create_connection()
    try:
        cur = conn.cursor()
        # Get schedules where event_time is in the past and not reminded
        cur.execute("SELECT id, user_id, event_name, event_time FROM schedules WHERE event_time <= ? AND is_reminded = 0", (datetime.now(),))
        rows = cur.fetchall()
        return rows
    except Error as e:
        print(f"Error getting due schedules: {e}")
        return []
    finally:
        if conn:
            conn.close()

def mark_schedule_reminded(schedule_id):
    """Mark a schedule as reminded."""
    conn = create_connection()
    sql = 'UPDATE schedules SET is_reminded = 1 WHERE id = ?'
    try:
        cur = conn.cursor()
        cur.execute(sql, (schedule_id,))
        conn.commit()
    except Error as e:
        print(f"Error marking schedule as reminded: {e}")
    finally:
        if conn:
            conn.close()

def get_due_tasks():
    """Query all tasks that are due today and not reminded."""
    conn = create_connection()
    try:
        cur = conn.cursor()
        # Get tasks where due_date is today and not reminded
        cur.execute("SELECT id, user_id, task_name FROM tasks WHERE due_date = ? AND completed = 0 AND is_reminded = 0", (datetime.now().date(),))
        rows = cur.fetchall()
        return rows
    except Error as e:
        print(f"Error getting due tasks: {e}")
        return []
    finally:
        if conn:
            conn.close()

def mark_task_reminded(task_id):
    """Mark a task as reminded."""
    conn = create_connection()
    sql = 'UPDATE tasks SET is_reminded = 1 WHERE id = ?'
    try:
        cur = conn.cursor()
        cur.execute(sql, (task_id,))
        conn.commit()
    except Error as e:
        print(f"Error marking task as reminded: {e}")
    finally:
        if conn:
            conn.close()


def initialize_database():
    """Initialize the database and create tables if they don't exist."""
    conn = create_connection()
    if conn is not None:
        create_tables(conn)
        conn.close()
        print("Database initialized successfully.")
    else:
        print("Error! Cannot create the database connection.")

if __name__ == '__main__':
    initialize_database()
