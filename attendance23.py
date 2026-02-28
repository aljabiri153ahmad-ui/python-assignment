import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v22.db"

CLASSES = {
    "Group-A": ["ليان", "سيف", "نور", "كريم", "رهف"],
    "Group-B": ["جود", "حسن", "مها"]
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

        self.title("Attendance System V22 (Quick Mode)")
        self.geometry("900x650")

        self.section_var = tk.StringVar(value="Group-A")
        self.date_var = tk.StringVar(value=str(date.today()))
        self.student_status = {}
        self.student_buttons = {}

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

        self.students_frame = tk.Frame(self)
        self.students_frame.pack(padx=15, pady=15)

        ttk.Button(self, text="Save", command=self.save_data).pack(pady=5)
        ttk.Button(self, text="Load", command=self.load_data).pack()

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

        self.student_status.clear()
        self.student_buttons.clear()

        students = CLASSES[self.section_var.get()]

        for i, student in enumerate(students):

            btn = tk.Button(
                self.students_frame,
                text=student,
                width=15,
                bg="lightcoral",
                command=lambda s=student: self.mark_present(s)
            )

            btn.grid(row=i // 3, column=i % 3, padx=10, pady=10)

            self.student_status[student] = "Absent"
            self.student_buttons[student] = btn

        self.update_stats()

    # ---------------- Mark Present ----------------

    def mark_present(self, student):

        self.student_status[student] = "Present"
        self.student_buttons[student].config(bg="lightgreen")

        self.update_stats()

    # ---------------- Save ----------------

    def save_data(self):

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM attendance
            WHERE section=? AND att_date=?
        """, (self.section_var.get(), self.date_var.get()))

        for student, status in self.student_status.items():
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

        total = len(self.student_status)
        present = sum(1 for s in self.student_status.values() if s == "Present")
        absent = total - present
        percent = (present / total) * 100 if total > 0 else 0

        self.result_label.config(
            text=f"Present: {present} | Absent: {absent} | Attendance: {percent:.1f}%"
        )


if __name__ == "__main__":
    create_db()
    app = AttendanceApp()
    app.mainloop()