import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v28.db"

CLASSES = {
    "Class-A": ["ليان", "سيف", "نور", "كريم"],
    "Class-B": ["رهف", "جود", "حسن"]
}

def create_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance(
            section TEXT,
            att_date TEXT,
            student TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()


class AttendanceApp(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("Attendance System V28")
        self.geometry("900x600")

        self.section_var = tk.StringVar(value="Class-A")
        self.date_var = tk.StringVar(value=str(date.today()))

        self.build_ui()
        self.load_students()

    # ---------------- UI ----------------

    def build_ui(self):

        top = ttk.Frame(self)
        top.pack(pady=10)

        ttk.Label(top, text="Section:").grid(row=0, column=0)
        combo = ttk.Combobox(
            top,
            textvariable=self.section_var,
            values=list(CLASSES.keys()),
            state="readonly"
        )
        combo.grid(row=0, column=1)
        combo.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        ttk.Label(top, text="Date:").grid(row=0, column=2)
        ttk.Entry(top, textvariable=self.date_var).grid(row=0, column=3)

        self.tree = ttk.Treeview(
            self,
            columns=("student", "status"),
            show="headings"
        )

        self.tree.heading("student", text="Student")
        self.tree.heading("status", text="Status")

        self.tree.pack(fill="both", expand=True, padx=15, pady=15)

        self.tree.bind("<Button-3>", self.show_menu)  # كليك يمين

        ttk.Button(self, text="Save",
                   command=self.save_data).pack(pady=5)

        ttk.Button(self, text="Load",
                   command=self.load_data).pack()

        self.result_label = ttk.Label(self, text="")
        self.result_label.pack(pady=5)

        # إنشاء القائمة المنبثقة
        self.menu = tk.Menu(self, tearoff=0)
        self.menu.add_command(label="Present",
                              command=lambda: self.set_status("Present"))
        self.menu.add_command(label="Absent",
                              command=lambda: self.set_status("Absent"))

        self.selected_item = None

    # ---------------- Load Students ----------------

    def load_students(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        for student in CLASSES[self.section_var.get()]:
            self.tree.insert("", "end", values=(student, "Absent"))

        self.update_stats()

    # ---------------- Show Menu ----------------

    def show_menu(self, event):

        item = self.tree.identify_row(event.y)
        if item:
            self.selected_item = item
            self.menu.post(event.x_root, event.y_root)

    # ---------------- Set Status ----------------

    def set_status(self, status):

        if self.selected_item:
            student = self.tree.item(self.selected_item, "values")[0]
            self.tree.item(self.selected_item, values=(student, status))
            self.update_stats()

    # ---------------- Save ----------------

    def save_data(self):

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM attendance
            WHERE section=? AND att_date=?
        """, (self.section_var.get(), self.date_var.get()))

        for item in self.tree.get_children():
            student, status = self.tree.item(item, "values")
            cur.execute("""
                INSERT INTO attendance
                VALUES (?, ?, ?, ?)
            """, (self.section_var.get(),
                  self.date_var.get(),
                  student,
                  status))

        conn.commit()
        conn.close()

        messagebox.showinfo("Saved", "Attendance saved successfully.")

    # ---------------- Load ----------------

    def load_data(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT student, status
            FROM attendance
            WHERE section=? AND att_date=?
        """, (self.section_var.get(), self.date_var.get()))

        rows = cur.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)

        self.update_stats()

    # ---------------- Statistics ----------------

    def update_stats(self):

        total = len(self.tree.get_children())
        present = sum(1 for item in self.tree.get_children()
                      if self.tree.item(item, "values")[1] == "Present")

        absent = total - present
        percent = (present / total) * 100 if total > 0 else 0

        self.result_label.config(
            text=f"Present: {present} | Absent: {absent} | Attendance: {percent:.1f}%"
        )


if __name__ == "__main__":
    create_db()
    app = AttendanceApp()
    app.mainloop()