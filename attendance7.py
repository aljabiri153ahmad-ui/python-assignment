import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v8.db"

CLASSES = {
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
        self.vars = {}

        self.build_ui()
        self.load_students()

    # ---------------- UI ----------------

    def build_ui(self):

        frame = ttk.Frame(self)
        frame.pack(pady=10)

        ttk.Label(frame, text="Section:").grid(row=0, column=0)
        combo = ttk.Combobox(frame,
                             textvariable=self.section_var,
                             values=list(CLASSES.keys()),
                             state="readonly")
        combo.grid(row=0, column=1)
        combo.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        ttk.Label(frame, text="Date:").grid(row=0, column=2)
        ttk.Entry(frame, textvariable=self.date_var).grid(row=0, column=3)

        self.students_frame = ttk.Frame(self)
        self.students_frame.pack(pady=15)

        ttk.Button(self, text="Save",
                   command=self.save_data).pack()

        ttk.Button(self, text="Load",
                   command=self.load_data).pack(pady=5)

        self.result_label = ttk.Label(self, text="")
        self.result_label.pack(pady=5)

        self.tree = ttk.Treeview(self,
                                 columns=("student", "present"),
                                 show="headings")

        self.tree.heading("student", text="Student")
        self.tree.heading("present", text="Present (1/0)")
        self.tree.pack(fill="both", expand=True)

    # ---------------- Load Students ----------------

    def load_students(self):

        for w in self.students_frame.winfo_children():
            w.destroy()

        self.vars.clear()

        for i, student in enumerate(CLASSES[self.section_var.get()]):
            var = tk.IntVar(value=1)
            self.vars[student] = var

            ttk.Label(self.students_frame, text=student).grid(row=i, column=0)
            ttk.Checkbutton(self.students_frame,
                            variable=var).grid(row=i, column=1)

    # ---------------- Save ----------------

    def save_data(self):

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        total = len(self.vars)
        present_count = 0

        for student, var in self.vars.items():
            value = var.get()
            cur.execute("""
                INSERT OR REPLACE INTO attendance
                VALUES (?, ?, ?, ?)
            """, (self.section_var.get(),
                  self.date_var.get(),
                  student,
                  value))

            if value == 1:
                present_count += 1

        conn.commit()
        conn.close()

        absent_count = total - present_count
        absence_percent = (absent_count / total) * 100 if total > 0 else 0

        self.result_label.config(
            text=f"Absent: {absent_count} | Absence Rate: {absence_percent:.1f}%"
        )

        messagebox.showinfo("Done", "Attendance saved.")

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