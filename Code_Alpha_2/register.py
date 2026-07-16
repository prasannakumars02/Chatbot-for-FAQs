from __future__ import annotations

import sqlite3

import customtkinter as ctk
from tkinter import messagebox


def create_frame(parent, app):
    frame = ctk.CTkFrame(parent, corner_radius=0)
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(0, weight=1)

    card = ctk.CTkFrame(frame, corner_radius=22, fg_color="#111827")
    card.place(relx=0.5, rely=0.5, anchor="center")

    ctk.CTkLabel(card, text="Create Account", font=("Segoe UI", 28, "bold")).grid(row=0, column=0, padx=40, pady=(34, 8), columnspan=2)
    ctk.CTkLabel(card, text="Register a user profile for chatbot access", font=("Segoe UI", 14), text_color="#9ca3af").grid(row=1, column=0, padx=40, pady=(0, 20), columnspan=2)

    name_entry = ctk.CTkEntry(card, width=340, placeholder_text="Full name")
    name_entry.grid(row=2, column=0, padx=40, pady=(0, 12), columnspan=2)
    email_entry = ctk.CTkEntry(card, width=340, placeholder_text="Email address")
    email_entry.grid(row=3, column=0, padx=40, pady=(0, 12), columnspan=2)
    password_entry = ctk.CTkEntry(card, width=340, placeholder_text="Password", show="*")
    password_entry.grid(row=4, column=0, padx=40, pady=(0, 12), columnspan=2)
    confirm_entry = ctk.CTkEntry(card, width=340, placeholder_text="Confirm password", show="*")
    confirm_entry.grid(row=5, column=0, padx=40, pady=(0, 12), columnspan=2)

    show_password_var = ctk.BooleanVar(value=False)

    def toggle_password() -> None:
        show_value = "" if show_password_var.get() else "*"
        password_entry.configure(show=show_value)
        confirm_entry.configure(show=show_value)

    ctk.CTkCheckBox(card, text="Show password", variable=show_password_var, command=toggle_password).grid(row=6, column=0, padx=40, pady=(0, 8), sticky="w", columnspan=2)

    def handle_register() -> None:
        name = name_entry.get().strip()
        email = email_entry.get().strip().lower()
        password = password_entry.get()
        confirm = confirm_entry.get()
        if not name or not email or not password:
            messagebox.showerror("Register", "Fill in all fields.")
            return
        if len(password) < 6:
            messagebox.showerror("Register", "Password must be at least 6 characters long.")
            return
        if password != confirm:
            messagebox.showerror("Register", "Passwords do not match.")
            return
        try:
            app.db.create_user(name, email, password)
        except sqlite3.IntegrityError:
            messagebox.showerror("Register", "That email is already registered.")
            return
        messagebox.showinfo("Register", "Account created successfully.")
        app.show_login()

    ctk.CTkButton(card, text="Register", width=340, height=40, command=handle_register).grid(row=7, column=0, padx=40, pady=(8, 12), columnspan=2)
    ctk.CTkButton(card, text="Back to login", width=340, height=38, fg_color="#334155", hover_color="#475569", command=app.show_login).grid(row=8, column=0, padx=40, pady=(0, 34), columnspan=2)
    return frame
