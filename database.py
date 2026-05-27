import sqlite3
import os
from datetime import datetime
import threading


class Database:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.conn = sqlite3.connect('file_explorer.db', check_same_thread=False)
            self.cursor = self.conn.cursor()
            self.init_tables()
            self.initialized = True

    def init_tables(self):
        # Files table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS files (
                file_id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL UNIQUE,
                file_type TEXT,
                file_size INTEGER,
                created_date TEXT,
                modified_date TEXT
            )
        ''')

        # Folders table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS folders (
                folder_id INTEGER PRIMARY KEY AUTOINCREMENT,
                folder_name TEXT NOT NULL,
                parent_directory TEXT NOT NULL,
                created_date TEXT
            )
        ''')

        # Process table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS processes (
                pid INTEGER PRIMARY KEY AUTOINCREMENT,
                process_name TEXT NOT NULL,
                process_state TEXT,
                burst_time INTEGER,
                arrival_time INTEGER,
                priority INTEGER,
                memory_usage INTEGER,
                file_path TEXT
            )
        ''')

        self.conn.commit()

    def add_file(self, file_path, file_name, file_type, file_size):
        try:
            now = datetime.now().isoformat()
            self.cursor.execute('''
                INSERT OR REPLACE INTO files (file_name, file_path, file_type, file_size, created_date, modified_date)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (file_name, file_path, file_type, file_size, now, now))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error adding file: {e}")
            return False

    def delete_file(self, file_path):
        try:
            self.cursor.execute('DELETE FROM files WHERE file_path = ?', (file_path,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False

    def get_all_files(self):
        self.cursor.execute('SELECT * FROM files ORDER BY file_name')
        return self.cursor.fetchall()

    def search_files(self, query):
        self.cursor.execute('''
            SELECT * FROM files 
            WHERE file_name LIKE ? OR file_type LIKE ?
            ORDER BY file_name
        ''', (f'%{query}%', f'%{query}%'))
        return self.cursor.fetchall()

    def add_folder(self, folder_name, parent_directory):
        try:
            now = datetime.now().isoformat()
            self.cursor.execute('''
                INSERT INTO folders (folder_name, parent_directory, created_date)
                VALUES (?, ?, ?)
            ''', (folder_name, parent_directory, now))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error adding folder: {e}")
            return False

    def get_folders(self, parent_directory):
        self.cursor.execute('SELECT * FROM folders WHERE parent_directory = ?', (parent_directory,))
        return self.cursor.fetchall()

    def add_process(self, process_name, file_path, burst_time, priority, memory_usage):
        self.cursor.execute('''
            INSERT INTO processes (process_name, process_state, burst_time, arrival_time, priority, memory_usage, file_path)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (process_name, 'NEW', burst_time, 0, priority, memory_usage, file_path))
        self.conn.commit()
        return self.cursor.lastrowid

    def update_process_state(self, pid, state):
        self.cursor.execute('UPDATE processes SET process_state = ? WHERE pid = ?', (state, pid))
        self.conn.commit()

    def get_all_processes(self):
        self.cursor.execute('SELECT * FROM processes ORDER BY arrival_time')
        return self.cursor.fetchall()

    def close(self):
        self.conn.close()