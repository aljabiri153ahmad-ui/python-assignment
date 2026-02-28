import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v19.db"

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

        self.title("Attendance System V19")
        self.geometry("900x600")

        self.section_var = tk.StringVar(value="Class-A")
        self.date_var = tk.StringVar(value=str(date.today()))
        self.student_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Present")

        self.build_ui()

    # ---------------- UI ----------------

    def build_ui(self):

        top = ttk.Frame(self)
        top.pack(pady=10)

        ttk.Label(top, text="Section:").grid(row=0, column=0)
        section_combo = ttk.Combobox(
            top,
            textvariable=self.section_var,
            values=list(CLASSES.keys()),
            state="readonly"
        )
        section_combo.grid(row=0, column=1)
        section_combo.bind("<<ComboboxSelected>>", self.update_students)

        ttk.Label(top, text="Date:").grid(row=0, column=2)
        ttk.Entry(top, textvariable=self.date_var).grid(row=0, column=3)

        input_frame = ttk.LabelFrame(self, text="Register Attendance", padding=10)
        input_frame.pack(fill="x", padx=15, pady=10)

        ttk.Label(input_frame, text="Student:").grid(row=0, column=0)
        self.student_combo = ttk.Combobox(
            input_frame,
            textvariable=self.student_var,
            state="readonly"
        )
        self.student_combo.grid(row=0, column=1)

        ttk.Label(input_frame, text="Status:").grid(row=0, column=2)
        ttk.Combobox(
            input_frame,
            textvariable=self.status_var,
            values=["Present", "Absent"],
            state="readonly"
        ).grid(row=0, column=3)

        ttk.Button(
            input_frame,
            text="Register",
            command=self.add_record
        ).grid(row=0, column=4, padx=10)

        self.tree = ttk.Treeview(
            self,
            columns=("student", "status"),
            show="headings"
        )

        self.tree.heading("student", text="Student")
        self.tree.heading("status", text="Status")
        self.tree.pack(fill="both", expand=True, padx=15, pady=10)

        ttk.Button(self, text="Save", command=self.save_data).pack(pady=5)
        ttk.Button(self, text="Load", command=self.load_data).pack()

        self.result_label = ttk.Label(self, text="")
        self.result_label.pack(pady=5)

        self.update_students()

    # ---------------- Update Students ----------------

    def update_students(self, event=None):
        students = CLASSES[self.section_var.get()]
        self.student_combo["values"] = students
        if students:
            self.student_var.set(students[0])

        for item in self.tree.get_children():
            self.tree.delete(item)

        self.update_stats()

    # ---------------- Add Record ----------------

    def add_record(self):

        student = self.student_var.get()
        status = self.status_var.get()

        if not student:
            return

        # منع التكرار
        for item in self.tree.get_children():
            if self.tree.item(item, "values")[0] == student:
                messagebox.showwarning("Warning", "Student already registered.")
                return

        self.tree.insert("", "end", values=(student, status))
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