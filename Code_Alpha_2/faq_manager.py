from __future__ import annotations

import csv
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk


class FAQManagerFrame(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, corner_radius=18, fg_color="#111827")
        self.app = app
        self.selected_faq_id = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=18, pady=(18, 8))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="FAQ Management", font=("Segoe UI", 22, "bold"), text_color="#f8fafc").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text="Add, edit, delete, search, or import FAQs from CSV and Excel.", font=("Segoe UI", 13), text_color="#94a3b8").grid(row=1, column=0, sticky="w", pady=(4, 0))

        left = ctk.CTkFrame(self, corner_radius=18, fg_color="#0f172a")
        left.grid(row=1, column=0, sticky="nsew", padx=(18, 10), pady=(0, 18))
        left.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(left, text="FAQ Form", font=("Segoe UI", 18, "bold"), text_color="#f8fafc").grid(row=0, column=0, padx=16, pady=(16, 10), sticky="w")
        self.question_entry = ctk.CTkEntry(left, placeholder_text="Question")
        self.question_entry.grid(row=1, column=0, padx=16, pady=6, sticky="ew")
        self.answer_entry = ctk.CTkTextbox(left, height=140, fg_color="#0b1220", border_width=0, wrap="word")
        self.answer_entry.grid(row=2, column=0, padx=16, pady=6, sticky="ew")
        self.category_entry = ctk.CTkEntry(left, placeholder_text="Category")
        self.category_entry.grid(row=3, column=0, padx=16, pady=6, sticky="ew")

        actions = ctk.CTkFrame(left, fg_color="transparent")
        actions.grid(row=4, column=0, padx=16, pady=(10, 12), sticky="ew")
        actions.grid_columnconfigure((0, 1), weight=1)
        ctk.CTkButton(actions, text="Add / Update", command=self.save_faq).grid(row=0, column=0, padx=(0, 6), sticky="ew")
        ctk.CTkButton(actions, text="Clear", fg_color="#374151", hover_color="#4b5563", command=self.clear_form).grid(row=0, column=1, padx=(6, 0), sticky="ew")
        ctk.CTkButton(left, text="Delete Selected", fg_color="#b91c1c", hover_color="#991b1b", command=self.delete_selected).grid(row=5, column=0, padx=16, pady=(0, 8), sticky="ew")
        ctk.CTkButton(left, text="Import CSV / Excel", fg_color="#334155", hover_color="#475569", command=self.import_file).grid(row=6, column=0, padx=16, pady=(0, 16), sticky="ew")

        right = ctk.CTkFrame(self, corner_radius=18, fg_color="#0f172a")
        right.grid(row=1, column=1, sticky="nsew", padx=(10, 18), pady=(0, 18))
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        search_bar = ctk.CTkFrame(right, fg_color="transparent")
        search_bar.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        search_bar.grid_columnconfigure(0, weight=1)
        self.search_entry = ctk.CTkEntry(search_bar, placeholder_text="Search FAQs")
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(search_bar, text="Search", width=100, command=self.search).grid(row=0, column=1)
        ctk.CTkButton(search_bar, text="Reload", width=90, fg_color="#374151", hover_color="#4b5563", command=self.refresh).grid(row=0, column=2, padx=(8, 0))

        columns = ("ID", "Question", "Answer", "Category")
        self.tree = ttk.Treeview(right, columns=columns, show="headings", height=16)
        for column in columns:
            self.tree.heading(column, text=column)
            self.tree.column(column, anchor="w", width=160 if column != "Answer" else 320)
        scrollbar = ttk.Scrollbar(right, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=1, column=0, sticky="nsew", padx=(16, 0), pady=(0, 16))
        scrollbar.grid(row=1, column=1, sticky="ns", pady=(0, 16))
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.load_data()

    def refresh(self) -> None:
        self.load_data(self.search_entry.get().strip())

    def search(self) -> None:
        self.load_data(self.search_entry.get().strip())

    def load_data(self, search_term: str = "") -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        for faq in self.app.db.list_faqs(search_term):
            self.tree.insert("", "end", values=(faq["faq_id"], faq["question"], faq["answer"], faq["category"]))

    def on_select(self, _event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return
        values = self.tree.item(selected[0], "values")
        self.selected_faq_id = int(values[0])
        self.question_entry.delete(0, "end")
        self.question_entry.insert(0, values[1])
        self.answer_entry.configure(state="normal")
        self.answer_entry.delete("1.0", "end")
        self.answer_entry.insert("end", values[2])
        self.answer_entry.configure(state="normal")
        self.category_entry.delete(0, "end")
        self.category_entry.insert(0, values[3])

    def clear_form(self) -> None:
        self.selected_faq_id = None
        self.question_entry.delete(0, "end")
        self.answer_entry.delete("1.0", "end")
        self.category_entry.delete(0, "end")
        self.tree.selection_remove(self.tree.selection())

    def save_faq(self) -> None:
        question = self.question_entry.get().strip()
        answer = self.answer_entry.get("1.0", "end").strip()
        category = self.category_entry.get().strip() or "General"
        if not question or not answer:
            messagebox.showwarning("FAQ", "Question and answer are required.")
            return
        if self.selected_faq_id is None:
            self.app.db.add_faq(question, answer, category)
        else:
            self.app.db.update_faq(self.selected_faq_id, question, answer, category)
        self.app.refresh_dashboard()
        self.refresh()
        self.clear_form()

    def delete_selected(self) -> None:
        if self.selected_faq_id is None:
            messagebox.showinfo("FAQ", "Select a FAQ first.")
            return
        if not messagebox.askyesno("Delete FAQ", "Delete the selected FAQ?"):
            return
        self.app.db.delete_faq(self.selected_faq_id)
        self.app.refresh_dashboard()
        self.refresh()
        self.clear_form()

    def import_file(self) -> None:
        file_path = filedialog.askopenfilename(filetypes=[("CSV or Excel", "*.csv *.xlsx"), ("CSV files", "*.csv"), ("Excel files", "*.xlsx")])
        if not file_path:
            return
        path = Path(file_path)
        try:
            if path.suffix.lower() == ".csv":
                with open(path, "r", encoding="utf-8-sig", newline="") as handle:
                    count = self.app.db.import_faq_rows(csv.DictReader(handle))
            else:
                from openpyxl import load_workbook

                workbook = load_workbook(path)
                sheet = workbook.active
                headers = [cell.value for cell in next(sheet.iter_rows(min_row=1, max_row=1))]
                rows = []
                for row in sheet.iter_rows(min_row=2, values_only=True):
                    rows.append({str(headers[index]): value for index, value in enumerate(row) if index < len(headers) and value is not None})
                count = self.app.db.import_faq_rows(rows)
        except Exception as exc:
            messagebox.showerror("Import Failed", str(exc))
            return
        self.app.refresh_dashboard()
        self.refresh()
        messagebox.showinfo("FAQ Import", f"Imported {count} FAQs.")


def create_frame(parent, app, **kwargs):
    return FAQManagerFrame(parent, app)
