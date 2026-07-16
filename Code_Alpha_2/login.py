from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox


def create_frame(parent, app):
    frame = ctk.CTkFrame(parent, corner_radius=0)
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(0, weight=1)

    card = ctk.CTkFrame(frame, corner_radius=22, fg_color="#111827")
    card.place(relx=0.5, rely=0.5, anchor="center")
    card.grid_columnconfigure(0, weight=1)

    ctk.CTkLabel(card, text="Welcome Back", font=("Segoe UI", 28, "bold")).grid(row=0, column=0, padx=40, pady=(34, 8))
    ctk.CTkLabel(card, text="Sign in to access the chatbot dashboard", font=("Segoe UI", 14), text_color="#9ca3af").grid(row=1, column=0, padx=40, pady=(0, 24))

    email_entry = ctk.CTkEntry(card, width=340, placeholder_text="Email address")
    email_entry.grid(row=2, column=0, padx=40, pady=(0, 14))
    email_entry.insert(0, app.db.get_setting("remember_email", ""))

    password_entry = ctk.CTkEntry(card, width=340, placeholder_text="Password", show="*")
    password_entry.grid(row=3, column=0, padx=40, pady=(0, 14))

    options = ctk.CTkFrame(card, fg_color="transparent")
    options.grid(row=4, column=0, padx=40, pady=(0, 10), sticky="ew")
    options.grid_columnconfigure(0, weight=1)
    remember_var = ctk.BooleanVar(value=True)
    remember_me = ctk.CTkCheckBox(options, text="Remember me", variable=remember_var)
    remember_me.grid(row=0, column=0, sticky="w")

    show_password_var = ctk.BooleanVar(value=False)

    def toggle_password() -> None:
        password_entry.configure(show="" if show_password_var.get() else "*")

    show_password = ctk.CTkCheckBox(options, text="Show password", variable=show_password_var, command=toggle_password)
    show_password.grid(row=0, column=1, sticky="e")

    def handle_login() -> None:
        email = email_entry.get().strip()
        password = password_entry.get()
        if not email or not password:
            messagebox.showerror("Login", "Enter both email and password.")
            return
        user = app.db.authenticate_user(email, password)
        if not user:
            messagebox.showerror("Login Failed", "Invalid email or password.")
            return
        app.context.current_user = user
        app.db.update_setting("remember_email", email if remember_me.get() else "")
        app.show_dashboard()

    ctk.CTkButton(card, text="Login", width=340, height=40, command=handle_login).grid(row=5, column=0, padx=40, pady=(8, 12))
    ctk.CTkButton(card, text="Create account", width=340, height=38, fg_color="#334155", hover_color="#475569", command=app.show_register).grid(row=6, column=0, padx=40, pady=(0, 10))

    def forgot_password() -> None:
        messagebox.showinfo("Forgot Password", "Use the database tools or extend this module with password recovery logic.")

    ctk.CTkButton(card, text="Forgot password?", width=340, height=34, fg_color="transparent", hover_color="#1f2937", command=forgot_password).grid(row=7, column=0, padx=40, pady=(0, 34))
    return frame
