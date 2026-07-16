from __future__ import annotations

import hashlib
import hmac
import os
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Optional


@dataclass
class AppContext:
    db: Any
    current_user: Optional[Dict[str, Any]] = None
    theme: str = "dark"
    font_size: int = 14
    chat_theme: str = "midnight"
    notifications: bool = True
    last_question: str = ""
    settings: Dict[str, Any] = field(default_factory=dict)


def normalize_whitespace(text: str) -> str:
    return " ".join(text.strip().split())


def format_timestamp(value: Optional[str] = None) -> str:
    if value:
        return value
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def today_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def current_time_str() -> str:
    return datetime.now().strftime("%H:%M:%S")


def hash_password(password: str, salt: Optional[str] = None) -> str:
    salt_bytes = bytes.fromhex(salt) if salt else os.urandom(16)
    if isinstance(salt_bytes, bytes):
        salt_hex = salt_bytes.hex()
    else:
        salt_hex = salt
        salt_bytes = bytes.fromhex(salt_hex)
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt_bytes, 120000)
    return f"{salt_hex}${derived.hex()}"


def verify_password(password: str, stored_value: str) -> bool:
    try:
        salt_hex, digest_hex = stored_value.split("$", 1)
    except ValueError:
        return False
    comparison = hash_password(password, salt_hex)
    return hmac.compare_digest(comparison, stored_value)


def safe_float(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default
