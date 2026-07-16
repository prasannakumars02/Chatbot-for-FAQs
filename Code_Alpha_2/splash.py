from __future__ import annotations

import customtkinter as ctk


class SplashScreen(ctk.CTkToplevel):
    def __init__(self, master, on_complete) -> None:
        super().__init__(master)
        self.on_complete = on_complete
        self.overrideredirect(True)
        self.geometry(self._center_geometry(560, 320))
        self.configure(fg_color="#101820")
        self.attributes("-topmost", True)

        wrapper = ctk.CTkFrame(self, corner_radius=28, fg_color="#142033")
        wrapper.pack(fill="both", expand=True, padx=18, pady=18)

        ctk.CTkLabel(
            wrapper,
            text="AI-Powered FAQ Chatbot",
            font=("Segoe UI", 28, "bold"),
            text_color="#f5f7ff",
        ).pack(pady=(42, 8))
        ctk.CTkLabel(
            wrapper,
            text="Loading NLP models, database, and dashboard...",
            font=("Segoe UI", 15),
            text_color="#b9c7e6",
        ).pack(pady=(0, 28))

        self.progress_label = ctk.CTkLabel(wrapper, text="Preparing workspace", font=("Segoe UI", 13))
        self.progress_label.pack(pady=(0, 10))
        self.progress = ctk.CTkProgressBar(wrapper, width=360)
        self.progress.pack(pady=(0, 12))
        self.progress.set(0.0)
        ctk.CTkLabel(wrapper, text="Powered by TF-IDF + Cosine Similarity", font=("Segoe UI", 12), text_color="#8ea0c8").pack()

        self._step = 0
        self._animate()
        self.after(2400, self.finish)

    def _center_geometry(self, width: int, height: int) -> str:
        self.update_idletasks()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        left = int((screen_width - width) / 2)
        top = int((screen_height - height) / 2)
        return f"{width}x{height}+{left}+{top}"

    def _animate(self) -> None:
        self._step = (self._step + 1) % 100
        self.progress.set(self._step / 100)
        label = ["Preparing workspace", "Loading authentication", "Warming analytics", "Starting dashboard"][self._step % 4]
        self.progress_label.configure(text=label)
        self.after(120, self._animate)

    def finish(self) -> None:
        if self.winfo_exists():
            self.destroy()
        self.master.deiconify()
        self.on_complete()
