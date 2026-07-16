from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox


class ProfileFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, corner_radius=18, fg_color="#111827")
        self.app = app

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=18, pady=(18, 8))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="User Profile", font=("Segoe UI", 22, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text="Edit account details, change password, and review activity summary.", font=("Segoe UI", 13), text_color="#94a3b8").grid(row=1, column=0, sticky="w", pady=(4, 0))

        left = ctk.CTkFrame(self, corner_radius=18, fg_color="#0f172a")
        left.grid(row=1, column=0, sticky="nsew", padx=(18, 10), pady=(0, 18))
        left.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(left, text="Account Details", font=("Segoe UI", 18, "bold"), text_color="#f8fafc").grid(row=0, column=0, padx=16, pady=(16, 10), sticky="w")
        self.name_entry = ctk.CTkEntry(left, placeholder_text="Name")
        self.name_entry.grid(row=1, column=0, padx=16, pady=6, sticky="ew")
        self.email_entry = ctk.CTkEntry(left, placeholder_text="Email")
        self.email_entry.grid(row=2, column=0, padx=16, pady=6, sticky="ew")
        ctk.CTkButton(left, text="Save Profile", command=self.save_profile).grid(row=3, column=0, padx=16, pady=(10, 16), sticky="ew")

        password_box = ctk.CTkFrame(left, fg_color="#0b1220")
        password_box.grid(row=4, column=0, padx=16, pady=(0, 16), sticky="ew")
        password_box.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(password_box, text="Change Password", font=("Segoe UI", 16, "bold"), text_color="#f8fafc").grid(row=0, column=0, padx=14, pady=(14, 10), sticky="w")
        self.old_password = ctk.CTkEntry(password_box, placeholder_text="Current password", show="*")
        self.old_password.grid(row=1, column=0, padx=14, pady=5, sticky="ew")
        self.new_password = ctk.CTkEntry(password_box, placeholder_text="New password", show="*")
        self.new_password.grid(row=2, column=0, padx=14, pady=5, sticky="ew")
        self.confirm_password = ctk.CTkEntry(password_box, placeholder_text="Confirm new password", show="*")
        self.confirm_password.grid(row=3, column=0, padx=14, pady=5, sticky="ew")
        ctk.CTkButton(password_box, text="Update Password", command=self.change_password).grid(row=4, column=0, padx=14, pady=(10, 14), sticky="ew")

        right = ctk.CTkFrame(self, corner_radius=18, fg_color="#0f172a")
        right.grid(row=1, column=1, sticky="nsew", padx=(10, 18), pady=(0, 18))
        right.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(right, text="Activity Summary", font=("Segoe UI", 18, "bold"), text_color="#f8fafc").grid(row=0, column=0, padx=16, pady=(16, 10), sticky="w")
        self.summary_box = ctk.CTkTextbox(right, fg_color="#0b1220", border_width=0)
        self.summary_box.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="nsew")

        self.refresh()

    def refresh(self) -> None:
        user = self.app.context.current_user or {}
        self.name_entry.delete(0, "end")
        self.name_entry.insert(0, user.get("name", ""))
        self.email_entry.delete(0, "end")
        self.email_entry.insert(0, user.get("email", ""))
        chats = self.app.db.list_chat_history(user_id=user.get("user_id")) if user.get("user_id") else []
        reports = self.app.db.list_reports(user.get("user_id")) if user.get("user_id") else []
        self.summary_box.configure(state="normal")
        self.summary_box.delete("1.0", "end")
        self.summary_box.insert("end", f"User ID: {user.get('user_id', '-') }\n")
        self.summary_box.insert("end", f"Role: {user.get('role', 'user').capitalize()}\n")
        self.summary_box.insert("end", f"Account created: {user.get('created_date', '-') }\n\n")
        self.summary_box.insert("end", f"Chat conversations: {len(chats)}\n")
        self.summary_box.insert("end", f"Reports generated: {len(reports)}\n")
        self.summary_box.configure(state="normal")

    def save_profile(self) -> None:
        user = self.app.context.current_user or {}
        user_id = user.get("user_id")
        if not user_id:
            return
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip().lower()
        if not name or not email:
            messagebox.showwarning("Profile", "Name and email are required.")
            return
        self.app.db.update_user_profile(user_id, name, email)
        self.app.context.current_user = self.app.db.fetch_one("SELECT * FROM Users WHERE user_id = ?", (user_id,))
        self.refresh()
        messagebox.showinfo("Profile", "Profile updated successfully.")

    def change_password(self) -> None:
        user = self.app.context.current_user or {}
        email = user.get("email", "")
        if not email:
            return
        old_password = self.old_password.get()
        new_password = self.new_password.get()
        confirm_password = self.confirm_password.get()
        if not old_password or not new_password:
            messagebox.showwarning("Password", "Enter your current and new password.")
            return
        if new_password != confirm_password:
            messagebox.showwarning("Password", "New passwords do not match.")
            return
        if not self.app.db.authenticate_user(email, old_password):
            messagebox.showerror("Password", "Current password is incorrect.")
            return
        self.app.db.update_password(user["user_id"], new_password)
        self.old_password.delete(0, "end")
        self.new_password.delete(0, "end")
        self.confirm_password.delete(0, "end")
        messagebox.showinfo("Password", "Password changed successfully.")


def create_frame(parent, app, **kwargs):
    return ProfileFrame(parent, app)
