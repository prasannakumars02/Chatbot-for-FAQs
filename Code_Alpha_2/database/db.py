from __future__ import annotations

import csv
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

from utils.helper import current_time_str, format_timestamp, hash_password, normalize_whitespace, today_str, verify_password


class DatabaseManager:
    def __init__(self, db_path: Optional[str] = None) -> None:
        base_dir = Path(__file__).resolve().parent
        self.db_path = Path(db_path) if db_path else base_dir / "chatbot.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(
                """
                PRAGMA foreign_keys = ON;

                CREATE TABLE IF NOT EXISTS Users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'user',
                    created_date TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS FAQs (
                    faq_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    category TEXT NOT NULL DEFAULT 'General'
                );

                CREATE TABLE IF NOT EXISTS ChatHistory (
                    chat_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    user_question TEXT NOT NULL,
                    bot_answer TEXT NOT NULL,
                    confidence_score REAL NOT NULL DEFAULT 0,
                    date TEXT NOT NULL,
                    time TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES Users(user_id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS Reports (
                    report_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    report_type TEXT NOT NULL,
                    generated_date TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES Users(user_id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS Settings (
                    setting_key TEXT PRIMARY KEY,
                    setting_value TEXT NOT NULL
                );
                """
            )

    def execute(self, query: str, parameters: Sequence[Any] = ()) -> int:
        with self.connect() as connection:
            cursor = connection.execute(query, tuple(parameters))
            connection.commit()
            return cursor.lastrowid

    def fetch_all(self, query: str, parameters: Sequence[Any] = ()) -> List[Dict[str, Any]]:
        with self.connect() as connection:
            rows = connection.execute(query, tuple(parameters)).fetchall()
        return [dict(row) for row in rows]

    def fetch_one(self, query: str, parameters: Sequence[Any] = ()) -> Optional[Dict[str, Any]]:
        with self.connect() as connection:
            row = connection.execute(query, tuple(parameters)).fetchone()
        return dict(row) if row else None

    def create_default_admin(self) -> None:
        if self.fetch_one("SELECT user_id FROM Users WHERE role = 'admin' LIMIT 1"):
            return
        self.create_user("Administrator", "admin@example.com", "admin123", role="admin")

    def create_user(self, name: str, email: str, password: str, role: str = "user") -> int:
        password_hash = hash_password(password)
        return self.execute(
            "INSERT INTO Users (name, email, password, role, created_date) VALUES (?, ?, ?, ?, ?)",
            (normalize_whitespace(name), email.strip().lower(), password_hash, role, format_timestamp()),
        )

    def authenticate_user(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        user = self.fetch_one("SELECT * FROM Users WHERE email = ? LIMIT 1", (email.strip().lower(),))
        if not user:
            return None
        if verify_password(password, user["password"]):
            return user
        return None

    def update_user_profile(self, user_id: int, name: str, email: str) -> None:
        self.execute(
            "UPDATE Users SET name = ?, email = ? WHERE user_id = ?",
            (normalize_whitespace(name), email.strip().lower(), user_id),
        )

    def update_password(self, user_id: int, new_password: str) -> None:
        self.execute("UPDATE Users SET password = ? WHERE user_id = ?", (hash_password(new_password), user_id))

    def list_users(self) -> List[Dict[str, Any]]:
        return self.fetch_all("SELECT * FROM Users ORDER BY created_date DESC")

    def delete_user(self, user_id: int) -> None:
        self.execute("DELETE FROM Users WHERE user_id = ?", (user_id,))

    def add_faq(self, question: str, answer: str, category: str = "General") -> int:
        return self.execute(
            "INSERT INTO FAQs (question, answer, category) VALUES (?, ?, ?)",
            (normalize_whitespace(question), normalize_whitespace(answer), normalize_whitespace(category) or "General"),
        )

    def update_faq(self, faq_id: int, question: str, answer: str, category: str) -> None:
        self.execute(
            "UPDATE FAQs SET question = ?, answer = ?, category = ? WHERE faq_id = ?",
            (normalize_whitespace(question), normalize_whitespace(answer), normalize_whitespace(category) or "General", faq_id),
        )

    def delete_faq(self, faq_id: int) -> None:
        self.execute("DELETE FROM FAQs WHERE faq_id = ?", (faq_id,))

    def list_faqs(self, search_term: str = "") -> List[Dict[str, Any]]:
        if search_term:
            term = f"%{search_term.strip().lower()}%"
            return self.fetch_all(
                "SELECT * FROM FAQs WHERE LOWER(question) LIKE ? OR LOWER(answer) LIKE ? OR LOWER(category) LIKE ? ORDER BY faq_id DESC",
                (term, term, term),
            )
        return self.fetch_all("SELECT * FROM FAQs ORDER BY faq_id DESC")

    def import_faq_rows(self, rows: Iterable[Dict[str, str]]) -> int:
        inserted = 0
        for row in rows:
            question = row.get("question") or row.get("Question") or ""
            answer = row.get("answer") or row.get("Answer") or ""
            category = row.get("category") or row.get("Category") or "General"
            if question and answer:
                self.add_faq(question, answer, category)
                inserted += 1
        return inserted

    def load_faq_csv(self, file_path: str) -> int:
        with open(file_path, "r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            return self.import_faq_rows(reader)

    def save_chat(self, user_id: int, user_question: str, bot_answer: str, confidence_score: float) -> int:
        return self.execute(
            "INSERT INTO ChatHistory (user_id, user_question, bot_answer, confidence_score, date, time) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, normalize_whitespace(user_question), bot_answer, confidence_score, today_str(), current_time_str()),
        )

    def list_chat_history(self, user_id: Optional[int] = None, search_term: str = "", start_date: str = "", end_date: str = "") -> List[Dict[str, Any]]:
        query = "SELECT * FROM ChatHistory WHERE 1=1"
        parameters: List[Any] = []
        if user_id is not None:
            query += " AND user_id = ?"
            parameters.append(user_id)
        if search_term:
            query += " AND LOWER(user_question) LIKE ?"
            parameters.append(f"%{search_term.strip().lower()}%")
        if start_date:
            query += " AND date >= ?"
            parameters.append(start_date)
        if end_date:
            query += " AND date <= ?"
            parameters.append(end_date)
        query += " ORDER BY chat_id DESC"
        return self.fetch_all(query, parameters)

    def delete_chat(self, chat_id: int) -> None:
        self.execute("DELETE FROM ChatHistory WHERE chat_id = ?", (chat_id,))

    def dashboard_stats(self) -> Dict[str, Any]:
        total_users = self.fetch_one("SELECT COUNT(*) AS count FROM Users") or {"count": 0}
        total_chats = self.fetch_one("SELECT COUNT(*) AS count FROM ChatHistory") or {"count": 0}
        todays_questions = self.fetch_one("SELECT COUNT(*) AS count FROM ChatHistory WHERE date = ?", (today_str(),)) or {"count": 0}
        most_asked = self.fetch_one(
            "SELECT user_question AS question, COUNT(*) AS count FROM ChatHistory GROUP BY user_question ORDER BY count DESC, chat_id DESC LIMIT 1"
        ) or {"question": "No chat yet", "count": 0}
        recent_activity = self.fetch_all(
            "SELECT user_question, bot_answer, confidence_score, date, time FROM ChatHistory ORDER BY chat_id DESC LIMIT 5"
        )
        return {
            "total_users": total_users["count"],
            "total_chats": total_chats["count"],
            "todays_questions": todays_questions["count"],
            "most_asked": most_asked.get("question", "No chat yet"),
            "most_asked_count": most_asked.get("count", 0),
            "recent_activity": recent_activity,
        }

    def usage_by_date(self, days: int = 30) -> List[Dict[str, Any]]:
        return self.fetch_all(
            """
            SELECT date, COUNT(*) AS count
            FROM ChatHistory
            WHERE date >= date('now', ?)
            GROUP BY date
            ORDER BY date ASC
            """,
            (f"-{days} day",),
        )

    def usage_by_month(self) -> List[Dict[str, Any]]:
        return self.fetch_all(
            """
            SELECT strftime('%Y-%m', date) AS month, COUNT(*) AS count
            FROM ChatHistory
            GROUP BY month
            ORDER BY month ASC
            """
        )

    def common_questions(self, limit: int = 10) -> List[Dict[str, Any]]:
        return self.fetch_all(
            "SELECT user_question AS question, COUNT(*) AS count FROM ChatHistory GROUP BY user_question ORDER BY count DESC, chat_id DESC LIMIT ?",
            (limit,),
        )

    def save_report(self, user_id: int, report_type: str) -> int:
        return self.execute(
            "INSERT INTO Reports (user_id, report_type, generated_date) VALUES (?, ?, ?)",
            (user_id, report_type, format_timestamp()),
        )

    def list_reports(self, user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        if user_id is None:
            return self.fetch_all("SELECT * FROM Reports ORDER BY report_id DESC")
        return self.fetch_all("SELECT * FROM Reports WHERE user_id = ? ORDER BY report_id DESC", (user_id,))

    def update_setting(self, key: str, value: str) -> None:
        self.execute(
            "INSERT INTO Settings (setting_key, setting_value) VALUES (?, ?) ON CONFLICT(setting_key) DO UPDATE SET setting_value = excluded.setting_value",
            (key, value),
        )

    def get_setting(self, key: str, default: str = "") -> str:
        row = self.fetch_one("SELECT setting_value FROM Settings WHERE setting_key = ?", (key,))
        return row["setting_value"] if row else default

    def backup_database(self, destination_path: str) -> str:
        target = Path(destination_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.db_path, target)
        return str(target)
