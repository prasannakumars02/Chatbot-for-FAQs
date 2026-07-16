from __future__ import annotations

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class AnalyticsFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, corner_radius=18, fg_color="#111827")
        self.app = app
        self.canvas = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 8))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="Analytics Dashboard", font=("Segoe UI", 22, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text="Visualize usage patterns, common questions, and chatbot activity.", font=("Segoe UI", 13), text_color="#94a3b8").grid(row=1, column=0, sticky="w", pady=(4, 0))

        self.body = ctk.CTkFrame(self, corner_radius=18, fg_color="#0f172a")
        self.body.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 18))
        self.body.grid_columnconfigure(0, weight=1)
        self.body.grid_rowconfigure(1, weight=1)

        toolbar = ctk.CTkFrame(self.body, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        toolbar.grid_columnconfigure(0, weight=1)
        ctk.CTkButton(toolbar, text="Refresh Charts", width=140, command=self.refresh).grid(row=0, column=1, sticky="e")

        self.chart_container = ctk.CTkFrame(self.body, fg_color="#0b1220")
        self.chart_container.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        self.chart_container.grid_columnconfigure(0, weight=1)
        self.chart_container.grid_rowconfigure(0, weight=1)

        self.refresh()

    def refresh(self) -> None:
        for widget in self.chart_container.winfo_children():
            widget.destroy()
        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None

        daily = self.app.db.usage_by_date(14)
        monthly = self.app.db.usage_by_month()
        common = self.app.db.common_questions(7)

        figure = Figure(figsize=(11, 7), dpi=100, facecolor="#0b1220")
        axes = figure.subplots(2, 2)
        axes = axes.flatten()

        ax1, ax2, ax3, ax4 = axes

        if daily:
            ax1.bar([row["date"] for row in daily], [row["count"] for row in daily], color="#38bdf8")
            ax1.tick_params(axis="x", rotation=45, labelsize=8, colors="#cbd5e1")
            ax1.tick_params(axis="y", labelsize=8, colors="#cbd5e1")
            ax1.set_title("Daily usage", color="#f8fafc", fontsize=11)
        else:
            ax1.text(0.5, 0.5, "No daily data", ha="center", va="center", color="#cbd5e1")
            ax1.set_axis_off()

        if monthly:
            ax2.plot([row["month"] for row in monthly], [row["count"] for row in monthly], color="#f97316", marker="o", linewidth=2.5)
            ax2.tick_params(axis="x", rotation=45, labelsize=8, colors="#cbd5e1")
            ax2.tick_params(axis="y", labelsize=8, colors="#cbd5e1")
            ax2.set_title("Monthly usage", color="#f8fafc", fontsize=11)
        else:
            ax2.text(0.5, 0.5, "No monthly data", ha="center", va="center", color="#cbd5e1")
            ax2.set_axis_off()

        if common:
            ax3.barh([row["question"][:32] for row in common][::-1], [row["count"] for row in common][::-1], color="#a78bfa")
            ax3.tick_params(axis="x", labelsize=8, colors="#cbd5e1")
            ax3.tick_params(axis="y", labelsize=8, colors="#cbd5e1")
            ax3.set_title("Most common questions", color="#f8fafc", fontsize=11)
        else:
            ax3.text(0.5, 0.5, "No question data", ha="center", va="center", color="#cbd5e1")
            ax3.set_axis_off()

        stats = self.app.db.dashboard_stats()
        ax4.axis("off")
        summary_lines = [
            f"Total users: {stats['total_users']}",
            f"Total conversations: {stats['total_chats']}",
            f"Today's questions: {stats['todays_questions']}",
            f"Top question: {stats['most_asked']}",
        ]
        ax4.text(0.02, 0.95, "Summary", color="#f8fafc", fontsize=13, fontweight="bold", va="top")
        ax4.text(0.02, 0.78, "\n".join(summary_lines), color="#cbd5e1", fontsize=11, va="top", linespacing=1.7)

        figure.tight_layout()
        self.canvas = FigureCanvasTkAgg(figure, master=self.chart_container)
        self.canvas.draw()
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")


def create_frame(parent, app, **kwargs):
    return AnalyticsFrame(parent, app)
