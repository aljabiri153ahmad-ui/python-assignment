import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v9.db"

GROUPS = {
    "G-1": ["محمود", "رغد", "ليث", "شهد"],
    "G-2": ["سيف", "ديما", "هادي"]
}


def create_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance(
            group_name TEXT,
            att_date TEXT,
            student_name TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()


class AttendanceApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Attendance System V9")
        self.geometry("820x560")

        self.group_var = tk.StringVar(value="G-1")
        self.date_var = tk.StringVar(value=str(date.today()))
        self.combo_vars = {}

        self.build_ui()
        self.load_students()

    # ---------------- UI ----------------

    def build_ui(self):

        header = ttk.Frame(self)
        header.pack(pady=10)

        ttk.Label(header, text="Group:").grid(row=0, column=0)
        combo = ttk.Combobox(header,
                             textvariable=self.group_var,
                             values=list(GROUPS.keys()),
                             state="readonly")
        combo.grid(row=0, column=1)
        combo.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        ttk.Label(header, text="Date:").grid(row=0, column=2)
        ttk.Entry(header, textvariable=self.date_var).grid(row=0, column=3)

        self.students_frame = ttk.LabelFrame(self, text="Select Status", padding=10)
        self.students_frame.pack(fill="x", padx=15, pady=10)

        ttk.Button(self, text="Save",
                   command=self.save_data).pack()

        ttk.Button(self, text="Load",
                   command=self.load_data).pack(pady=5)

        self.result_label = ttk.Label(self, text="")
        self.result_label.pack(pady=5)

        self.tree = ttk.Treeview(self,
                                 columns=("student", "status"),
                                 show="headings")

        self.tree.heading("student", text="Student")
        self.tree.heading("status", text="Status")

        self.tree.pack(fill="both", expand=True)

    # ---------------- Load Students ----------------

    def load_students(self):

        for widget in self.students_frame.winfo_children():
            widget.destroy()

        self.combo_vars.clear()

        students = GROUPS.get(self.group_var.get(), [])

        for i, student in enumerate(students):

            ttk.Label(self.students_frame, text=student).grid(row=i, column=0, padx=10, pady=5)

            combo = ttk.Combobox(self.students_frame,
                                 values=["Present", "Absent"],
                                 state="readonly",
                                 width=10)
            combo.set("Present")
            combo.grid(row=i, column=1)

            self.combo_vars[student] = combo

    # ---------------- Save ----------------

    def save_data(self):

        group = self.group_var.get()
        att_date = self.date_var.get()

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        # حذف القديم لنفس الصف والتاريخ
        cur.execute("""
            DELETE FROM attendance
            WHERE group_name=? AND att_date=?
        """, (group, att_date))

        absent_count = 0
        total = len(self.combo_vars)

        for student, combo in self.combo_vars.items():
            status = combo.get()

            cur.execute("""
                INSERT INTO attendance
                VALUES (?, ?, ?, ?)
            """, (group, att_date, student, status))

            if status == "Absent":
                absent_count += 1

        conn.commit()
        conn.close()

        present_count = total - absent_count
        absence_percent = (absent_count / total) * 100 if total > 0 else 0

        self.result_label.config(
            text=f"Present: {present_count} | Absent: {absent_count} | Absence Rate: {absence_percent:.1f}%"
        )

        messagebox.showinfo("Saved", "Attendance saved successfully.")

    # ---------------- Load ----------------

    def load_data(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT student_name, status
            FROM attendance
            WHERE group_name=? AND att_date=?
        """, (self.group_var.get(), self.date_var.get()))

        rows = cur.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)


if __name__ == "__main__":
    create_db()
    app = AttendanceApp()
    app.mainloop()