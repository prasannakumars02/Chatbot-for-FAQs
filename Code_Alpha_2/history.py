from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox, ttk


class HistoryFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, corner_radius=18, fg_color="#111827")
        self.app = app
        self.selected_chat_id = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 8))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="Chat History", font=("Segoe UI", 22, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text="Search, filter, delete, or reuse previous conversations.", font=("Segoe UI", 13), text_color="#94a3b8").grid(row=1, column=0, sticky="w", pady=(4, 0))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 18))
        body.grid_columnconfigure(0, weight=1)
        body.grid_rowconfigure(1, weight=1)

        filters = ctk.CTkFrame(body, corner_radius=18, fg_color="#0f172a")
        filters.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        filters.grid_columnconfigure((1, 3, 5), weight=1)
        ctk.CTkLabel(filters, text="Keyword").grid(row=0, column=0, padx=(16, 8), pady=14, sticky="w")
        self.keyword_entry = ctk.CTkEntry(filters, placeholder_text="Search text")
        self.keyword_entry.grid(row=0, column=1, sticky="ew", padx=(0, 12), pady=14)
        ctk.CTkLabel(filters, text="From").grid(row=0, column=2, padx=(0, 8), pady=14, sticky="w")
        self.start_entry = ctk.CTkEntry(filters, placeholder_text="YYYY-MM-DD")
        self.start_entry.grid(row=0, column=3, sticky="ew", padx=(0, 12), pady=14)
        ctk.CTkLabel(filters, text="To").grid(row=0, column=4, padx=(0, 8), pady=14, sticky="w")
        self.end_entry = ctk.CTkEntry(filters, placeholder_text="YYYY-MM-DD")
        self.end_entry.grid(row=0, column=5, sticky="ew", padx=(0, 12), pady=14)
        ctk.CTkButton(filters, text="Search", width=100, command=self.refresh).grid(row=0, column=6, padx=(0, 12))
        ctk.CTkButton(filters, text="Reset", width=90, fg_color="#374151", hover_color="#4b5563", command=self.reset_filters).grid(row=0, column=7, padx=(0, 16))

        content = ctk.CTkFrame(body, fg_color="transparent")
        content.grid(row=1, column=0, sticky="nsew")
        content.grid_columnconfigure(0, weight=2)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(content, corner_radius=18, fg_color="#0f172a")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left.grid_rowconfigure(1, weight=1)
        left.grid_columnconfigure(0, weight=1)

        columns = ("ID", "Date", "Time", "Question", "Confidence")
        self.tree = ttk.Treeview(left, columns=columns, show="headings", height=16)
        for column in columns:
            self.tree.heading(column, text=column)
            self.tree.column(column, width=140 if column != "Question" else 340, anchor="w")
        scrollbar = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=1, column=0, sticky="nsew", padx=(16, 0), pady=(0, 16))
        scrollbar.grid(row=1, column=1, sticky="ns", pady=(0, 16))
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        action_bar = ctk.CTkFrame(left, fg_color="transparent")
        action_bar.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        action_bar.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(action_bar, text="Reuse Question", command=self.reuse_question).grid(row=0, column=0, padx=(0, 6), sticky="ew")
        ctk.CTkButton(action_bar, text="Delete Selected", fg_color="#b91c1c", hover_color="#991b1b", command=self.delete_selected).grid(row=0, column=1, padx=(6, 0), sticky="ew")

        right = ctk.CTkFrame(content, corner_radius=18, fg_color="#0f172a")
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(right, text="Conversation Preview", font=("Segoe UI", 18, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        self.preview = ctk.CTkTextbox(right, fg_color="#0b1220", border_width=0, wrap="word")
        self.preview.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))

        self.refresh()

    def refresh(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        chats = self.app.db.list_chat_history(
            user_id=self.app.context.current_user["user_id"] if self.app.context.current_user else None,
            search_term=self.keyword_entry.get().strip(),
            start_date=self.start_entry.get().strip(),
            end_date=self.end_entry.get().strip(),
        )
        for chat in chats:
            self.tree.insert("", "end", values=(chat["chat_id"], chat["date"], chat["time"], chat["user_question"], f"{float(chat['confidence_score']):.0%}"))

    def reset_filters(self) -> None:
        self.keyword_entry.delete(0, "end")
        self.start_entry.delete(0, "end")
        self.end_entry.delete(0, "end")
        self.refresh()

    def on_select(self, _event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.selected_chat_id = int(values[0])
        chat = self.app.db.fetch_one("SELECT * FROM ChatHistory WHERE chat_id = ?", (self.selected_chat_id,))
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        if chat:
            self.preview.insert("end", f"Date: {chat['date']} {chat['time']}\n\nQuestion:\n{chat['user_question']}\n\nAnswer:\n{chat['bot_answer']}\n\nConfidence: {float(chat['confidence_score']):.0%}")
        self.preview.configure(state="normal")

    def reuse_question(self) -> None:
        if not self.selected_chat_id:
            messagebox.showinfo("History", "Select a conversation first.")
            return
        chat = self.app.db.fetch_one("SELECT user_question FROM ChatHistory WHERE chat_id = ?", (self.selected_chat_id,))
        if chat:
            self.app.open_chatbot(chat["user_question"])

    def delete_selected(self) -> None:
        if not self.selected_chat_id:
            messagebox.showinfo("History", "Select a conversation first.")
            return
        if not messagebox.askyesno("Delete", "Delete the selected chat history entry?"):
            return
        self.app.db.delete_chat(self.selected_chat_id)
        self.selected_chat_id = None
        self.refresh()
        self.preview.configure(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.configure(state="normal")


def create_frame(parent, app, **kwargs):
    return HistoryFrame(parent, app)
