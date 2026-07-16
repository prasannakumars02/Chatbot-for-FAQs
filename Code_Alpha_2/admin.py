from __future__ import annotations

from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk


class AdminFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, corner_radius=18, fg_color="#111827")
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 8))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="Admin Panel", font=("Segoe UI", 22, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text="Manage users, inspect statistics, and back up the database.", font=("Segoe UI", 13), text_color="#94a3b8").grid(row=1, column=0, sticky="w", pady=(4, 0))

        self.body = ctk.CTkFrame(self, corner_radius=18, fg_color="#0f172a")
        self.body.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 18))
        self.body.grid_columnconfigure(0, weight=1)
        self.body.grid_rowconfigure(1, weight=1)

        current_user = self.app.context.current_user or {}
        if current_user.get("role") != "admin":
            ctk.CTkLabel(self.body, text="Access denied. Admin permissions are required.", font=("Segoe UI", 16, "bold"), text_color="#fecaca").grid(row=0, column=0, padx=20, pady=20, sticky="w")
            return

        stats = self.app.db.dashboard_stats()
        stats_bar = ctk.CTkFrame(self.body, fg_color="transparent")
        stats_bar.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 10))
        for column in range(4):
            stats_bar.grid_columnconfigure(column, weight=1)
        cards = [
            ("Users", stats["total_users"]),
            ("Chats", stats["total_chats"]),
            ("FAQs", len(self.app.db.list_faqs())),
            ("Today", stats["todays_questions"]),
        ]
        for index, (label, value) in enumerate(cards):
            card = ctk.CTkFrame(stats_bar, corner_radius=16, fg_color="#111827")
            card.grid(row=0, column=index, padx=6, sticky="ew")
            ctk.CTkLabel(card, text=label, text_color="#94a3b8", font=("Segoe UI", 12)).pack(anchor="w", padx=16, pady=(14, 4))
            ctk.CTkLabel(card, text=str(value), text_color="#f8fafc", font=("Segoe UI", 22, "bold")).pack(anchor="w", padx=16, pady=(0, 14))

        content = ctk.CTkFrame(self.body, fg_color="transparent")
        content.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        content.grid_columnconfigure(0, weight=2)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(content, corner_radius=18, fg_color="#0b1220")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left.grid_rowconfigure(1, weight=1)
        left.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(left, text="Users", font=("Segoe UI", 18, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        columns = ("ID", "Name", "Email", "Role", "Created")
        self.tree = ttk.Treeview(left, columns=columns, show="headings", height=14)
        for column in columns:
            self.tree.heading(column, text=column)
            self.tree.column(column, width=150 if column != "Email" else 220, anchor="w")
        scrollbar = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=1, column=0, sticky="nsew", padx=(16, 0), pady=(0, 16))
        scrollbar.grid(row=1, column=1, sticky="ns", pady=(0, 16))

        buttons = ctk.CTkFrame(left, fg_color="transparent")
        buttons.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 16))
        buttons.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(buttons, text="Refresh", command=self.refresh).grid(row=0, column=0, padx=(0, 6), sticky="ew")
        ctk.CTkButton(buttons, text="Delete Selected User", fg_color="#b91c1c", hover_color="#991b1b", command=self.delete_selected).grid(row=0, column=1, padx=(6, 0), sticky="ew")

        right = ctk.CTkFrame(content, corner_radius=18, fg_color="#0b1220")
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(right, text="Backup & Snapshot", font=("Segoe UI", 18, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        ctk.CTkButton(right, text="Backup Database", command=self.backup_database).grid(row=1, column=0, padx=16, pady=8, sticky="ew")
        ctk.CTkButton(right, text="Generate Snapshot Report", fg_color="#334155", hover_color="#475569", command=self.generate_snapshot).grid(row=2, column=0, padx=16, pady=8, sticky="ew")
        self.snapshot = ctk.CTkTextbox(right, fg_color="#111827", border_width=0)
        self.snapshot.grid(row=3, column=0, padx=16, pady=(12, 16), sticky="nsew")
        self.refresh()

    def refresh(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        for user in self.app.db.list_users():
            self.tree.insert("", "end", values=(user["user_id"], user["name"], user["email"], user["role"], user["created_date"]))
        self.snapshot.configure(state="normal")
        self.snapshot.delete("1.0", "end")
        stats = self.app.db.dashboard_stats()
        self.snapshot.insert("end", f"Users: {stats['total_users']}\nChats: {stats['total_chats']}\nToday's questions: {stats['todays_questions']}\nMost asked: {stats['most_asked']}\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        self.snapshot.configure(state="normal")

    def delete_selected(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Admin", "Select a user first.")
            return
        values = self.tree.item(selected[0], "values")
        user_id = int(values[0])
        if not messagebox.askyesno("Delete User", f"Delete user {values[1]}?"):
            return
        self.app.db.delete_user(user_id)
        self.refresh()

    def backup_database(self) -> None:
        target = filedialog.asksaveasfilename(defaultextension=".db", initialfile=f"chatbot_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db", filetypes=[("SQLite Database", "*.db")])
        if not target:
            return
        try:
            backup_path = self.app.db.backup_database(target)
            messagebox.showinfo("Backup", f"Database backed up to {backup_path}")
        except Exception as exc:
            messagebox.showerror("Backup Failed", str(exc))

    def generate_snapshot(self) -> None:
        stats = self.app.db.dashboard_stats()
        self.snapshot.configure(state="normal")
        self.snapshot.insert("end", f"\nSnapshot generated at {datetime.now().strftime('%H:%M:%S')}\n")
        self.snapshot.insert("end", f"Summary: {stats['total_users']} users, {stats['total_chats']} chats, top question: {stats['most_asked']}\n")
        self.snapshot.configure(state="normal")


def create_frame(parent, app, **kwargs):
    return AdminFrame(parent, app)
