from __future__ import annotations

import customtkinter as ctk
from tkinter import messagebox


class SettingsFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, corner_radius=18, fg_color="#111827")
        self.app = app

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 8))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="Settings", font=("Segoe UI", 22, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text="Adjust theme, chat style, font size, and notifications.", font=("Segoe UI", 13), text_color="#94a3b8").grid(row=1, column=0, sticky="w", pady=(4, 0))

        card = ctk.CTkFrame(self, corner_radius=18, fg_color="#0f172a")
        card.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 18))
        card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(card, text="Appearance", font=("Segoe UI", 18, "bold"), text_color="#f8fafc").grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(16, 10))
        ctk.CTkLabel(card, text="Theme").grid(row=1, column=0, padx=16, pady=8, sticky="w")
        self.theme_menu = ctk.CTkOptionMenu(card, values=["dark", "light", "system"])
        self.theme_menu.grid(row=1, column=1, padx=16, pady=8, sticky="ew")

        ctk.CTkLabel(card, text="Font size").grid(row=2, column=0, padx=16, pady=8, sticky="w")
        self.font_slider = ctk.CTkSlider(card, from_=10, to=20, number_of_steps=10)
        self.font_slider.grid(row=2, column=1, padx=16, pady=8, sticky="ew")

        ctk.CTkLabel(card, text="Chat theme").grid(row=3, column=0, padx=16, pady=8, sticky="w")
        self.chat_theme_menu = ctk.CTkOptionMenu(card, values=["midnight", "ocean", "sunrise", "forest"])
        self.chat_theme_menu.grid(row=3, column=1, padx=16, pady=8, sticky="ew")

        ctk.CTkLabel(card, text="Notifications").grid(row=4, column=0, padx=16, pady=8, sticky="w")
        self.notifications_var = ctk.BooleanVar(value=True)
        self.notifications_switch = ctk.CTkSwitch(card, text="Enable app notifications", variable=self.notifications_var)
        self.notifications_switch.grid(row=4, column=1, padx=16, pady=8, sticky="w")

        ctk.CTkButton(card, text="Save Settings", command=self.save_settings).grid(row=5, column=0, columnspan=2, padx=16, pady=(14, 16), sticky="ew")

        self.refresh()

    def refresh(self) -> None:
        self.theme_menu.set(self.app.context.theme)
        self.chat_theme_menu.set(self.app.context.chat_theme)
        self.font_slider.set(self.app.context.font_size)
        self.notifications_var.set(bool(self.app.context.notifications))

    def save_settings(self) -> None:
        theme = self.theme_menu.get()
        chat_theme = self.chat_theme_menu.get()
        font_size = int(self.font_slider.get())
        notifications = self.notifications_var.get()
        self.app.context.theme = theme
        self.app.context.chat_theme = chat_theme
        self.app.context.font_size = font_size
        self.app.context.notifications = notifications
        self.app.db.update_setting("theme", theme)
        self.app.db.update_setting("chat_theme", chat_theme)
        self.app.db.update_setting("font_size", str(font_size))
        self.app.db.update_setting("notifications", "true" if notifications else "false")
        ctk.set_appearance_mode(theme)
        messagebox.showinfo("Settings", "Settings saved.")


def create_frame(parent, app, **kwargs):
    return SettingsFrame(parent, app)
