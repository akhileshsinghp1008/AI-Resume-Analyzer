"""
auth.py
Simple username/password authentication using salted SHA-256 hashing.
No external dependency (like bcrypt) required, keeping the app easy to install.
"""

import hashlib
import os
import re
from typing import Optional, Dict, Any, Tuple

from src.database import DatabaseManager


class AuthManager:
    """Handles user registration, login, and password verification."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    @staticmethod
    def _hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
        if salt is None:
            salt = os.urandom(16).hex()
        pwd_hash = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
        return pwd_hash, salt

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        return re.match(pattern, email) is not None

    def register(self, username: str, email: str, password: str) -> Tuple[bool, str]:
        """Register a new user. Returns (success, message)."""
        username = username.strip()
        email = email.strip().lower()

        if not username or not email or not password:
            return False, "All fields are required."
        if len(username) < 3:
            return False, "Username must be at least 3 characters."
        if not self._is_valid_email(email):
            return False, "Please enter a valid email address."
        if len(password) < 6:
            return False, "Password must be at least 6 characters."
        if self.db.get_user_by_username(username):
            return False, "Username already exists."

        pwd_hash, salt = self._hash_password(password)
        user_id = self.db.create_user(username, email, pwd_hash, salt)
        if user_id is None:
            return False, "Username or email already registered."
        return True, "Account created successfully. Please log in."

    def login(self, username: str, password: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Authenticate a user. Returns (success, message, user_record)."""
        user = self.db.get_user_by_username(username.strip())
        if not user:
            return False, "Invalid username or password.", None

        pwd_hash, _ = self._hash_password(password, user["salt"])
        if pwd_hash != user["password_hash"]:
            return False, "Invalid username or password.", None

        return True, "Login successful.", user
