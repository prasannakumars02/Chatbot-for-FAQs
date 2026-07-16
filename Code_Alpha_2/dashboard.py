from __future__ import annotations

from datetime import datetime

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from analytics import create_frame as create_analytics_frame
from admin import create_frame as create_admin_frame
from chatbot import create_frame as create_chatbot_frame
from faq_manager import create_frame as create_faq_frame
from history import create_frame as create_history_frame
from profile import create_frame as create_profile_frame
from reports import create_frame as create_reports_frame
from settings import create_frame as create_settings_frame


class DashboardView(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, corner_radius=0)
        self.app = app
        self.current_page_name = "Overview"
        self.current_page_frame = None
        self.overview_canvas = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color="#0f172a")
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar.grid_rowconfigure(12, weight=1)

        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color="#0b1220")
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(1, weight=1)

        self.header = ctk.CTkFrame(self.content, fg_color="#111827", corner_radius=0)
        self.header.grid(row=0, column=0, sticky="ew")
        self.header.grid_columnconfigure(0, weight=1)

        current_user = self.app.context.current_user or {}
        title_text = f"Welcome, {current_user.get('name', 'User')}"
        subtitle_text = current_user.get("role", "user").capitalize() + " dashboard"
        ctk.CTkLabel(self.header, text=title_text, font=("Segoe UI", 24, "bold"), text_color="#f3f4f6").grid(row=0, column=0, sticky="w", padx=24, pady=(18, 2))
        ctk.CTkLabel(self.header, text=subtitle_text, font=("Segoe UI", 13), text_color="#94a3b8").grid(row=1, column=0, sticky="w", padx=24, pady=(0, 18))

        self.page_host = ctk.CTkFrame(self.content, fg_color="#0b1220")
        self.page_host.grid(row=1, column=0, sticky="nsew")
        self.page_host.grid_columnconfigure(0, weight=1)
        self.page_host.grid_rowconfigure(0, weight=1)

        ctk.CTkLabel(self.sidebar, text="FAQ CHATBOT", font=("Segoe UI", 20, "bold"), text_color="#f8fafc").grid(row=0, column=0, padx=24, pady=(24, 8), sticky="w")
        ctk.CTkLabel(self.sidebar, text="NLP-powered support platform", font=("Segoe UI", 12), text_color="#94a3b8").grid(row=1, column=0, padx=24, pady=(0, 22), sticky="w")

        self.nav_buttons = {}
        nav_items = [
            ("Overview", self.show_overview),
            ("Chatbot", lambda: self.show_page("Chatbot")),
            ("FAQ Management", lambda: self.show_page("FAQ Management")),
            ("History", lambda: self.show_page("History")),
            ("Analytics", lambda: self.show_page("Analytics")),
            ("Reports", lambda: self.show_page("Reports")),
            ("Profile", lambda: self.show_page("Profile")),
            ("Settings", lambda: self.show_page("Settings")),
            ("Admin", lambda: self.show_page("Admin")),
        ]
        for index, (label, command) in enumerate(nav_items, start=2):
            button = ctk.CTkButton(
                self.sidebar,
                text=label,
                fg_color="#1e293b",
                hover_color="#334155",
                height=38,
                command=command,
            )
            button.grid(row=index, column=0, padx=18, pady=6, sticky="ew")
            self.nav_buttons[label] = button

        ctk.CTkButton(self.sidebar, text="Logout", height=38, fg_color="#b91c1c", hover_color="#991b1b", command=self.app.logout).grid(row=13, column=0, padx=18, pady=(10, 22), sticky="ew")

        self.show_overview()

    def _set_active_nav(self, active: str) -> None:
        for name, button in self.nav_buttons.items():
            button.configure(fg_color="#3b82f6" if name == active else "#1e293b")

    def _clear_host(self) -> None:
        for widget in self.page_host.winfo_children():
            widget.destroy()
        if self.overview_canvas is not None:
            self.overview_canvas.get_tk_widget().destroy()
            self.overview_canvas = None
        self.current_page_frame = None

    def refresh_overview(self) -> None:
        if self.current_page_name == "Overview":
            self.show_overview()

    def show_overview(self) -> None:
        self.current_page_name = "Overview"
        self._set_active_nav("Overview")
        self._clear_host()

        overview = ctk.CTkFrame(self.page_host, fg_color="#0b1220")
        overview.grid(row=0, column=0, sticky="nsew")
        overview.grid_columnconfigure((0, 1), weight=1)
        overview.grid_rowconfigure(1, weight=1)
        self.current_page_frame = overview

        stats = self.app.db.dashboard_stats()
        cards = [
            ("Total Users", stats["total_users"]),
            ("Total Conversations", stats["total_chats"]),
            ("Today's Questions", stats["todays_questions"]),
            ("Most Asked FAQ", stats["most_asked"]),
        ]
        card_row = ctk.CTkFrame(overview, fg_color="transparent")
        card_row.grid(row=0, column=0, columnspan=2, sticky="ew", padx=20, pady=(20, 10))
        for column in range(4):
            card_row.grid_columnconfigure(column, weight=1)

        for index, (label, value) in enumerate(cards):
            card = ctk.CTkFrame(card_row, corner_radius=18, fg_color="#111827")
            card.grid(row=0, column=index, padx=8, sticky="nsew")
            ctk.CTkLabel(card, text=label, font=("Segoe UI", 13), text_color="#94a3b8").pack(anchor="w", padx=18, pady=(16, 6))
            ctk.CTkLabel(card, text=str(value), font=("Segoe UI", 22, "bold"), text_color="#f8fafc", wraplength=220).pack(anchor="w", padx=18, pady=(0, 16))

        lower = ctk.CTkFrame(overview, fg_color="transparent")
        lower.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=20, pady=(6, 20))
        lower.grid_columnconfigure(0, weight=1)
        lower.grid_columnconfigure(1, weight=1)
        lower.grid_rowconfigure(0, weight=1)

        activity_card = ctk.CTkFrame(lower, corner_radius=18, fg_color="#111827")
        activity_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        ctk.CTkLabel(activity_card, text="Recent Activity", font=("Segoe UI", 16, "bold"), text_color="#f8fafc").pack(anchor="w", padx=18, pady=(16, 8))
        recent = ctk.CTkTextbox(activity_card, height=280, fg_color="#0f172a", border_width=0)
        recent.pack(fill="both", expand=True, padx=18, pady=(0, 18))
        for item in stats["recent_activity"]:
            recent.insert("end", f"{item['date']} {item['time']}\nQ: {item['user_question']}\nA: {item['bot_answer']}\nConfidence: {float(item['confidence_score']):.0%}\n\n")
        recent.configure(state="disabled")

        chart_card = ctk.CTkFrame(lower, corner_radius=18, fg_color="#111827")
        chart_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        ctk.CTkLabel(chart_card, text="Usage Trend", font=("Segoe UI", 16, "bold"), text_color="#f8fafc").pack(anchor="w", padx=18, pady=(16, 8))
        figure = Figure(figsize=(5.2, 3.2), dpi=100, facecolor="#111827")
        axis = figure.add_subplot(111)
        usage = self.app.db.usage_by_date(14)
        dates = [row["date"] for row in usage]
        counts = [row["count"] for row in usage]
        if dates:
            axis.plot(dates, counts, color="#60a5fa", linewidth=2.5, marker="o")
            axis.set_facecolor("#111827")
            axis.tick_params(axis="x", labelrotation=45, labelsize=8, colors="#cbd5e1")
            axis.tick_params(axis="y", labelsize=8, colors="#cbd5e1")
            axis.spines["bottom"].set_color("#475569")
            axis.spines["left"].set_color("#475569")
            axis.spines["top"].set_visible(False)
            axis.spines["right"].set_visible(False)
            axis.set_title("Last 14 days", color="#f8fafc", fontsize=11)
        else:
            axis.text(0.5, 0.5, "No usage data yet", ha="center", va="center", color="#cbd5e1", fontsize=11)
            axis.set_axis_off()
        figure.tight_layout()
        self.overview_canvas = FigureCanvasTkAgg(figure, master=chart_card)
        self.overview_canvas.draw()
        self.overview_canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 12))

    def show_page(self, page_name: str, **kwargs) -> None:
        self.current_page_name = page_name
        self._set_active_nav(page_name)
        self._clear_host()

        factory_map = {
            "Chatbot": create_chatbot_frame,
            "FAQ Management": create_faq_frame,
            "History": create_history_frame,
            "Analytics": create_analytics_frame,
            "Reports": create_reports_frame,
            "Profile": create_profile_frame,
            "Settings": create_settings_frame,
            "Admin": create_admin_frame,
        }
        factory = factory_map.get(page_name)
        if factory is None:
            self.show_overview()
            return
        frame = factory(self.page_host, self.app, **kwargs)
        frame.grid(row=0, column=0, sticky="nsew")
        self.current_page_frame = frame
        if hasattr(frame, "refresh"):
            frame.refresh()
