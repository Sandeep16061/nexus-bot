"""Nexus Bot User Authentication and Credential Management.

Provides persistent SQLite-backed credential storage, PBKDF2-HMAC password hashing,
user registration, and pre-seeded demo accounts.
"""

import hashlib
import os
import secrets
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Tuple, Dict, Any, List

from backend.config import settings


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _get_db_path(db_path: Optional[str] = None) -> Path:
    p = Path(db_path or settings.memory_db_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
    """Hash password with PBKDF2-HMAC-SHA256 and salt."""
    if not salt:
        salt = secrets.token_hex(16)
    pw_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        iterations=100000
    ).hex()
    return pw_hash, salt


def verify_password(password: str, pw_hash: str, salt: str) -> bool:
    """Verify incoming plain password against stored hash & salt."""
    computed, _ = hash_password(password, salt)
    return secrets.compare_digest(computed, pw_hash)


def init_auth_db(db_path: Optional[str] = None) -> None:
    """Create credentials table if not exists and seed default accounts."""
    path = _get_db_path(db_path)
    with sqlite3.connect(str(path)) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_credentials (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                display_name TEXT NOT NULL DEFAULT '',
                role TEXT NOT NULL DEFAULT 'user',
                created_at TEXT NOT NULL,
                last_login_at TEXT NOT NULL DEFAULT ''
            );
        """)
        # Seed default accounts if empty
        cur = conn.execute("SELECT COUNT(*) FROM user_credentials")
        count = cur.fetchone()[0]
        if count == 0:
            defaults = [
                ("sandeep", "nexus2026", "Sandeep (Lead)", "researcher"),
                ("admin", "admin123", "Nexus Administrator", "admin"),
                ("guest", "guest123", "Guest Researcher", "guest"),
            ]
            for uname, pwd, dname, role in defaults:
                pw_h, salt = hash_password(pwd)
                conn.execute("""
                    INSERT INTO user_credentials 
                    (username, password_hash, salt, display_name, role, created_at, last_login_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (uname, pw_h, salt, dname, role, _now(), _now()))
            conn.commit()


def verify_user(username: str, password: str, db_path: Optional[str] = None) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """Validate username and password."""
    init_auth_db(db_path)
    clean_u = (username or "").strip().lower()
    clean_p = (password or "").strip()

    if not clean_u:
        return False, "Username is required.", None
    if not clean_p:
        return False, "Password is required.", None

    path = _get_db_path(db_path)
    with sqlite3.connect(str(path)) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.execute("SELECT * FROM user_credentials WHERE LOWER(username) = ?", (clean_u,))
        row = cur.fetchone()
        if not row:
            return False, f"User '{clean_u}' does not exist.", None

        if not verify_password(clean_p, row["password_hash"], row["salt"]):
            return False, "Incorrect password. Please try again.", None

        # Update last login
        conn.execute("UPDATE user_credentials SET last_login_at = ? WHERE username = ?", (_now(), row["username"]))
        conn.commit()

        user_info = {
            "username": row["username"],
            "display_name": row["display_name"] or row["username"],
            "role": row["role"],
            "created_at": row["created_at"],
            "last_login_at": _now()
        }
        return True, "Authentication successful.", user_info


def create_user(username: str, password: str, display_name: str = "", role: str = "user", db_path: Optional[str] = None) -> Tuple[bool, str]:
    """Register a new user account."""
    init_auth_db(db_path)
    clean_u = (username or "").strip().lower()
    clean_p = (password or "").strip()
    clean_d = (display_name or "").strip() or clean_u.title()

    if not clean_u or len(clean_u) < 3:
        return False, "Username must be at least 3 characters."
    if not clean_p or len(clean_p) < 4:
        return False, "Password must be at least 4 characters."

    path = _get_db_path(db_path)
    with sqlite3.connect(str(path)) as conn:
        cur = conn.execute("SELECT 1 FROM user_credentials WHERE LOWER(username) = ?", (clean_u,))
        if cur.fetchone():
            return False, f"Username '{clean_u}' is already taken."

        pw_h, salt = hash_password(clean_p)
        now = _now()
        conn.execute("""
            INSERT INTO user_credentials 
            (username, password_hash, salt, display_name, role, created_at, last_login_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (clean_u, pw_h, salt, clean_d, role, now, now))
        conn.commit()

    return True, f"Account '{clean_u}' registered successfully!"


def get_user(username: str, db_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Retrieve user metadata without sensitive credentials."""
    init_auth_db(db_path)
    path = _get_db_path(db_path)
    with sqlite3.connect(str(path)) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.execute("SELECT username, display_name, role, created_at, last_login_at FROM user_credentials WHERE LOWER(username) = ?", (username.strip().lower(),))
        row = cur.fetchone()
        if row:
            return dict(row)
        return None


def list_users(db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """List all registered users."""
    init_auth_db(db_path)
    path = _get_db_path(db_path)
    with sqlite3.connect(str(path)) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.execute("SELECT username, display_name, role, created_at, last_login_at FROM user_credentials ORDER BY last_login_at DESC")
        return [dict(r) for r in cur.fetchall()]
