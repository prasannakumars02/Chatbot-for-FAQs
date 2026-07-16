from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox

from models.faq_model import FAQModel


class ChatbotFrame(ctk.CTkFrame):
    def __init__(self, parent, app, prefill_question: str = ""):
        super().__init__(parent, corner_radius=18, fg_color="#111827")
        self.app = app
        self.model = FAQModel(self.app.db)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 10))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="Chatbot Module", font=("Segoe UI", 22, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text="Ask a question and the bot will search the FAQ dataset using TF-IDF and cosine similarity.", font=("Segoe UI", 13), text_color="#94a3b8").grid(row=1, column=0, sticky="w", pady=(4, 0))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 18))
        body.grid_columnconfigure(0, weight=2)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(body, corner_radius=18, fg_color="#0f172a")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(0, weight=1)

        self.chatbox = ctk.CTkTextbox(left, corner_radius=16, fg_color="#0b1220", border_width=0, wrap="word")
        self.chatbox.grid(row=0, column=0, sticky="nsew", padx=16, pady=(16, 10))
        self.chatbox.insert("end", "Bot: Hello. Ask me any FAQ-style question.\n\n")
        self.chatbox.configure(state="disabled")

        composer = ctk.CTkFrame(left, fg_color="transparent")
        composer.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 16))
        composer.grid_columnconfigure(0, weight=1)
        self.question_entry = ctk.CTkEntry(composer, placeholder_text="Type your question here")
        self.question_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.question_entry.bind("<Return>", lambda event: self.send_question())

        ctk.CTkButton(composer, text="Send", width=100, command=self.send_question).grid(row=0, column=1, padx=(0, 8))
        ctk.CTkButton(composer, text="Clear Chat", width=110, fg_color="#374151", hover_color="#4b5563", command=self.clear_chat).grid(row=0, column=2)

        right = ctk.CTkFrame(body, corner_radius=18, fg_color="#0f172a")
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(right, text="Match Details", font=("Segoe UI", 18, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        self.confidence_label = ctk.CTkLabel(right, text="Confidence: 0%", font=("Segoe UI", 13), text_color="#cbd5e1")
        self.confidence_label.grid(row=1, column=0, sticky="w", padx=16, pady=(0, 10))

        ctk.CTkLabel(right, text="Related Questions", font=("Segoe UI", 15, "bold"), text_color="#f8fafc").grid(row=2, column=0, sticky="w", padx=16, pady=(8, 6))
        self.related_frame = ctk.CTkFrame(right, fg_color="transparent")
        self.related_frame.grid(row=3, column=0, sticky="nsew", padx=16)
        self.related_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(right, text="Tips", font=("Segoe UI", 15, "bold"), text_color="#f8fafc").grid(row=4, column=0, sticky="w", padx=16, pady=(18, 6))
        tips = ctk.CTkLabel(
            right,
            text="Add more FAQs for stronger matches. The bot auto-saves each response to chat history.",
            font=("Segoe UI", 12),
            text_color="#94a3b8",
            wraplength=280,
            justify="left",
        )
        tips.grid(row=5, column=0, sticky="w", padx=16, pady=(0, 16))

        if prefill_question:
            self.question_entry.insert(0, prefill_question)

    def refresh(self) -> None:
        self.model.reload()

    def clear_chat(self) -> None:
        self.chatbox.configure(state="normal")
        self.chatbox.delete("1.0", "end")
        self.chatbox.insert("end", "Bot: Conversation cleared. Ask another question.\n\n")
        self.chatbox.configure(state="disabled")
        self.confidence_label.configure(text="Confidence: 0%")
        for widget in self.related_frame.winfo_children():
            widget.destroy()

    def _append_message(self, prefix: str, message: str) -> None:
        self.chatbox.configure(state="normal")
        self.chatbox.insert("end", f"{prefix}: {message}\n\n")
        self.chatbox.see("end")
        self.chatbox.configure(state="disabled")

    def _render_related(self, questions) -> None:
        for widget in self.related_frame.winfo_children():
            widget.destroy()
        if not questions:
            ctk.CTkLabel(self.related_frame, text="No related questions yet.", text_color="#94a3b8", wraplength=260, justify="left").grid(row=0, column=0, sticky="w")
            return
        for index, question in enumerate(questions):
            button = ctk.CTkButton(
                self.related_frame,
                text=question,
                anchor="w",
                fg_color="#1e293b",
                hover_color="#334155",
                command=lambda value=question: self.use_related_question(value),
            )
            button.grid(row=index, column=0, sticky="ew", pady=4)

    def use_related_question(self, question: str) -> None:
        self.question_entry.delete(0, "end")
        self.question_entry.insert(0, question)
        self.send_question()

    def send_question(self) -> None:
        question = self.question_entry.get().strip()
        if not question:
            messagebox.showwarning("Chatbot", "Type a question first.")
            return
        self.model.reload()
        result = self.model.answer(question)
        self._append_message("You", question)
        self._append_message("Bot", result.answer)
        self.confidence_label.configure(text=f"Confidence: {result.confidence:.0%} | Category: {result.category}")
        self._render_related(result.related_questions)
        if self.app.context.current_user:
            self.app.db.save_chat(
                self.app.context.current_user["user_id"],
                question,
                result.answer,
                result.confidence,
            )
        self.question_entry.delete(0, "end")


def create_frame(parent, app, **kwargs):
    return ChatbotFrame(parent, app, **kwargs)
