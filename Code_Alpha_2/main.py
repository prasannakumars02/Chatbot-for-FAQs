from __future__ import annotations

import csv
from pathlib import Path

import customtkinter as ctk

from database.db import DatabaseManager
from dashboard import DashboardView
from login import create_frame as create_login_frame
from register import create_frame as create_register_frame
from splash import SplashScreen
from utils.helper import AppContext


class FAQChatbotApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.title("AI-Powered FAQ Chatbot using NLP")
        self.geometry("1280x820")
        self.minsize(1100, 720)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.db = DatabaseManager()
        self.db.create_default_admin()
        self.seed_faqs()
        self.context = AppContext(db=self.db, settings={
            "theme": self.db.get_setting("theme", "dark"),
            "font_size": int(self.db.get_setting("font_size", "14") or 14),
            "chat_theme": self.db.get_setting("chat_theme", "midnight"),
            "notifications": self.db.get_setting("notifications", "true") != "false",
        })
        self.active_view = None
        self.dashboard_view = None
        self.withdraw()
        self.splash = SplashScreen(self, self.start_application)

    def seed_faqs(self) -> None:
        if self.db.list_faqs():
            return
        dataset_path = Path(__file__).resolve().parent / "dataset" / "faqs.csv"
        if dataset_path.exists():
            with open(dataset_path, "r", encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                self.db.import_faq_rows(reader)

    def start_application(self) -> None:
        self.deiconify()
        self.show_login()

    def clear_view(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

    def show_login(self) -> None:
        self.clear_view()
        self.dashboard_view = None
        self.active_view = create_login_frame(self, self)
        self.active_view.pack(fill="both", expand=True)

    def show_register(self) -> None:
        self.clear_view()
        self.active_view = create_register_frame(self, self)
        self.active_view.pack(fill="both", expand=True)

    def show_dashboard(self) -> None:
        self.clear_view()
        self.dashboard_view = DashboardView(self, self)
        self.dashboard_view.pack(fill="both", expand=True)
        self.active_view = self.dashboard_view

    def open_chatbot(self, prefill_question: str = "") -> None:
        if not self.dashboard_view:
            self.show_dashboard()
        if self.dashboard_view:
            self.dashboard_view.show_page("Chatbot", prefill_question=prefill_question)

    def refresh_dashboard(self) -> None:
        if self.dashboard_view:
            self.dashboard_view.refresh_overview()

    def logout(self) -> None:
        self.context.current_user = None
        self.db.update_setting("remember_email", "")
        self.show_login()

    def on_close(self) -> None:
        self.destroy()


if __name__ == "__main__":
    app = FAQChatbotApp()
    app.mainloop()
