import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v8.db"

SECTIONS = {
    "Sec-1": ["خالد", "ميساء", "علاء", "رنا"],
    "Sec-2": ["سليم", "فرح", "جواد"]
}


def create_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance(
            section TEXT,
            att_date TEXT,
            student TEXT,
            present INTEGER,
            PRIMARY KEY(section, att_date, student)
        )
    """)
    conn.commit()
    conn.close()


class AttendanceApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Attendance System V8")
        self.geometry("800x550")

        self.section_var = tk.StringVar(value="Sec-1")
        self.date_var = tk.StringVar(value=str(date.today()))
        self.check_vars = {}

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
            values=list(SECTIONS.keys()),
            state="readonly"
        )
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

        self.result_label = ttk.Label(self, text="")
        self.result_label.pack(pady=5)

        table_frame = ttk.LabelFrame(self, text="Daily Record", padding=10)
        table_frame.pack(fill="both", expand=True, padx=15, pady=5)

        self.tree = ttk.Treeview(
            table_frame,
            columns=("student", "present"),
            show="headings"
        )

        self.tree.heading("student", text="Student")
        self.tree.heading("present", text="Present (1=Yes / 0=No)")

        self.tree.pack(fill="both", expand=True)

    # ---------------- Load Students ----------------

    def load_students(self):

        for widget in self.students_frame.winfo_children():
            widget.destroy()

        self.check_vars.clear()

        students = SECTIONS.get(self.section_var.get(), [])

        for i, student in enumerate(students):
            var = tk.IntVar(value=1)
            self.check_vars[student] = var

            ttk.Label(self.students_frame, text=student).grid(row=i, column=0, padx=10, pady=5)
            ttk.Checkbutton(self.students_frame,
                            variable=var).grid(row=i, column=1)

    # ---------------- Save ----------------

    def save_data(self):

        section = self.section_var.get()
        att_date = self.date_var.get()

        if section == "" or att_date == "":
            messagebox.showerror("Error", "Please complete all fields.")
            return

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        present_count = 0
        total = len(self.check_vars)

        for student, var in self.check_vars.items():
            value = var.get()

            cur.execute("""
                INSERT OR REPLACE INTO attendance
                VALUES (?, ?, ?, ?)
            """, (section, att_date, student, value))

            if value == 1:
                present_count += 1

        conn.commit()
        conn.close()

        absent_count = total - present_count
        percent = (present_count / total) * 100 if total > 0 else 0

        self.result_label.config(
            text=f"Present: {present_count} | Absent: {absent_count} | Attendance Rate: {percent:.1f}%"
        )

        messagebox.showinfo("Saved", "Attendance saved successfully.")

    # ---------------- Load ----------------

    def load_data(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT student, present
            FROM attendance
            WHERE section=? AND att_date=?
        """, (self.section_var.get(), self.date_var.get()))

        rows = cur.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)


if __name__ == "__main__":
    create_db()
    app = AttendanceApp()
    app.mainloop()