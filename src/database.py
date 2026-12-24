"""
database.py
Encapsulates all SQLite persistence for the app: users and analysis history.
"""

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Optional, List, Dict, Any


class DatabaseManager:
    """Handles all SQLite database operations for the Resume Analyzer app."""

    def __init__(self, db_path: str = "resume_analyzer.db"):
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS analysis_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    resume_filename TEXT,
                    ats_score REAL,
                    jd_match_score REAL,
                    extracted_skills TEXT,
                    missing_skills TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            """)

    def create_user(self, username: str, email: str, password_hash: str, salt: str) -> Optional[int]:
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO users (username, email, password_hash, salt, created_at) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (username, email, password_hash, salt, datetime.now().isoformat())
                )
                return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None

    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def save_analysis(self, user_id: int, resume_filename: str, ats_score: float,
                       jd_match_score: float, extracted_skills: str, missing_skills: str) -> int:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO analysis_history
                (user_id, resume_filename, ats_score, jd_match_score,
                 extracted_skills, missing_skills, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (user_id, resume_filename, ats_score, jd_match_score,
                  extracted_skills, missing_skills, datetime.now().isoformat()))
            return cursor.lastrowid

    def get_history_for_user(self, user_id: int) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM analysis_history WHERE user_id = ? ORDER BY created_at DESC",
                (user_id,)
            )
            return [dict(row) for row in cursor.fetchall()]

    def delete_analysis(self, analysis_id: int, user_id: int) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM analysis_history WHERE id = ? AND user_id = ?",
                (analysis_id, user_id),
            )
            return cursor.rowcount > 0