import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v10.db"

CLASSES = {
    "Level-1": ["عمر", "ليان", "سامي", "رهف"],
    "Level-2": ["كريم", "نور", "مها"]
}


def create_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance(
            class_name TEXT,
            att_date TEXT,
            student_name TEXT,
            status TEXT,
            PRIMARY KEY(class_name, att_date, student_name)
        )
    """)
    conn.commit()
    conn.close()


class AttendanceApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Attendance System V10")
        self.geometry("800x550")

        self.class_var = tk.StringVar(value="Level-1")
        self.date_var = tk.StringVar(value=str(date.today()))
        self.status_vars = {}

        self.build_ui()
        self.load_students()

    # ---------------- UI ----------------

    def build_ui(self):

        top = ttk.Frame(self)
        top.pack(pady=10)

        ttk.Label(top, text="Class:").grid(row=0, column=0)
        combo = ttk.Combobox(top,
                             textvariable=self.class_var,
                             values=list(CLASSES.keys()),
                             state="readonly")
        combo.grid(row=0, column=1)
        combo.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        ttk.Label(top, text="Date:").grid(row=0, column=2)
        ttk.Entry(top, textvariable=self.date_var).grid(row=0, column=3)

        self.students_frame = ttk.LabelFrame(self, text="Mark Attendance", padding=10)
        self.students_frame.pack(fill="x", padx=15, pady=10)

        ttk.Button(self, text="Save Attendance",
                   command=self.save_data).pack()

        ttk.Button(self, text="Load Record",
                   command=self.load_data).pack(pady=5)

        table_frame = ttk.LabelFrame(self, text="Daily Record", padding=10)
        table_frame.pack(fill="both", expand=True, padx=15, pady=5)

        self.tree = ttk.Treeview(table_frame,
                                 columns=("student", "status"),
                                 show="headings")

        self.tree.heading("student", text="Student")
        self.tree.heading("status", text="Status")

        self.tree.pack(fill="both", expand=True)

    # ---------------- Load Students ----------------

    def load_students(self):

        for widget in self.students_frame.winfo_children():
            widget.destroy()

        self.status_vars.clear()

        for i, student in enumerate(CLASSES[self.class_var.get()]):
            var = tk.StringVar(value="Present")
            self.status_vars[student] = var

            ttk.Label(self.students_frame, text=student).grid(row=i, column=0)

            frame = ttk.Frame(self.students_frame)
            frame.grid(row=i, column=1)

            ttk.Radiobutton(frame, text="Present",
                            variable=var, value="Present").pack(side="left")
            ttk.Radiobutton(frame, text="Absent",
                            variable=var, value="Absent").pack(side="left")

    # ---------------- Save ----------------

    def save_data(self):

        class_name = self.class_var.get()
        att_date = self.date_var.get()

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        present_count = 0
        total = len(self.status_vars)

        for student, var in self.status_vars.items():
            status = var.get()

            cur.execute("""
                INSERT OR REPLACE INTO attendance
                VALUES (?, ?, ?, ?)
            """, (class_name, att_date, student, status))

            if status == "Present":
                present_count += 1

        conn.commit()
        conn.close()

        absent_count = total - present_count
        percent = (present_count / total) * 100 if total > 0 else 0

        messagebox.showinfo(
            "Statistics",
            f"Present: {present_count}\nAbsent: {absent_count}\nAttendance Rate: {percent:.1f}%"
        )

    # ---------------- Load ----------------

    def load_data(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT student_name, status
            FROM attendance
            WHERE class_name=? AND att_date=?
        """, (self.class_var.get(), self.date_var.get()))

        rows = cur.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)


if __name__ == "__main__":
    create_db()
    app = AttendanceApp()
    app.mainloop()