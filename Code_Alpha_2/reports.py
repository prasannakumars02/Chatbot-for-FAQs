from __future__ import annotations

from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk

from utils.export import export_to_excel, export_to_pdf, export_to_word


class ReportsFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, corner_radius=18, fg_color="#111827")
        self.app = app

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=18, pady=(18, 8))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="Reports", font=("Segoe UI", 22, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text="Export history to PDF, Excel, or Word and track generated reports.", font=("Segoe UI", 13), text_color="#94a3b8").grid(row=1, column=0, sticky="w", pady=(4, 0))

        left = ctk.CTkFrame(self, corner_radius=18, fg_color="#0f172a")
        left.grid(row=1, column=0, sticky="nsew", padx=(18, 10), pady=(0, 18))
        left.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(left, text="Export Options", font=("Segoe UI", 18, "bold"), text_color="#f8fafc").grid(row=0, column=0, padx=16, pady=(16, 12), sticky="w")
        ctk.CTkButton(left, text="Export to PDF", command=lambda: self.export_history("pdf")).grid(row=1, column=0, padx=16, pady=6, sticky="ew")
        ctk.CTkButton(left, text="Export to Excel", command=lambda: self.export_history("xlsx")).grid(row=2, column=0, padx=16, pady=6, sticky="ew")
        ctk.CTkButton(left, text="Export to Word", command=lambda: self.export_history("docx")).grid(row=3, column=0, padx=16, pady=6, sticky="ew")
        ctk.CTkButton(left, text="Refresh Report List", fg_color="#374151", hover_color="#4b5563", command=self.refresh).grid(row=4, column=0, padx=16, pady=(12, 16), sticky="ew")

        right = ctk.CTkFrame(self, corner_radius=18, fg_color="#0f172a")
        right.grid(row=1, column=1, sticky="nsew", padx=(10, 18), pady=(0, 18))
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(right, text="Generated Reports", font=("Segoe UI", 18, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        columns = ("ID", "Type", "Generated")
        self.tree = ttk.Treeview(right, columns=columns, show="headings", height=15)
        for column in columns:
            self.tree.heading(column, text=column)
            self.tree.column(column, anchor="w", width=160)
        scrollbar = ttk.Scrollbar(right, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=1, column=0, sticky="nsew", padx=(16, 0), pady=(0, 16))
        scrollbar.grid(row=1, column=1, sticky="ns", pady=(0, 16))

        self.refresh()

    def refresh(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        user_id = self.app.context.current_user["user_id"] if self.app.context.current_user else None
        for report in self.app.db.list_reports(user_id):
            self.tree.insert("", "end", values=(report["report_id"], report["report_type"], report["generated_date"]))

    def export_history(self, filetype: str) -> None:
        records = self.app.db.list_chat_history(user_id=self.app.context.current_user["user_id"] if self.app.context.current_user else None)
        if not records:
            messagebox.showinfo("Reports", "No chat history to export yet.")
            return
        default_name = f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{filetype}"
        file_path = filedialog.asksaveasfilename(defaultextension=f".{filetype}", initialfile=default_name, filetypes=[(filetype.upper(), f"*.{filetype}")])
        if not file_path:
            return
        try:
            if filetype == "pdf":
                export_to_pdf(records, file_path)
            elif filetype == "xlsx":
                export_to_excel(records, file_path)
            else:
                export_to_word(records, file_path)
            if self.app.context.current_user:
                self.app.db.save_report(self.app.context.current_user["user_id"], filetype.upper())
            self.refresh()
            messagebox.showinfo("Reports", f"Exported successfully to {file_path}")
        except Exception as exc:
            messagebox.showerror("Export Failed", str(exc))


def create_frame(parent, app, **kwargs):
    return ReportsFrame(parent, app)
