import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v12.db"

CLASSES = {
    "Class-A": ["ليان", "حسين", "رند", "مالك"],
    "Class-B": ["جود", "سالم", "تالا"]
}


def create_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance(
            class_name TEXT,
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

        self.title("Attendance System V12")
        self.geometry("800x550")

        self.class_var = tk.StringVar(value="Class-A")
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

        self.students_frame = ttk.Frame(self)
        self.students_frame.pack(pady=15)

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

        for w in self.students_frame.winfo_children():
            w.destroy()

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

        # حذف السجل القديم لنفس الصف والتاريخ
        cur.execute("""
            DELETE FROM attendance
            WHERE class_name=? AND att_date=?
        """, (class_name, att_date))

        present_count = 0
        total = len(self.status_vars)

        for student, var in self.status_vars.items():
            status = var.get()

            cur.execute("""
                INSERT INTO attendance
                VALUES (?, ?, ?, ?)
            """, (class_name, att_date, student, status))

            if status == "Present":
                present_count += 1

        conn.commit()
        conn.close()

        absent_count = total - present_count
        percent = (present_count / total) * 100 if total > 0 else 0

        self.result_label.config(
            text=f"Present: {present_count} | Absent: {absent_count} | Attendance: {percent:.1f}%"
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