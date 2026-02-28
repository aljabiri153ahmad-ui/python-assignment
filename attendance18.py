import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v17.db"

CLASSES = {
    "Team-1": ["رامي", "ليلى", "سيف", "جود"],
    "Team-2": ["نور", "مها", "كريم"]
}

def create_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance(
            section TEXT,
            att_date TEXT,
            student TEXT,
            present INTEGER
        )
    """)
    conn.commit()
    conn.close()


class AttendanceApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Attendance System V17")
        self.geometry("850x600")

        self.section_var = tk.StringVar(value="Team-1")
        self.date_var = tk.StringVar(value=str(date.today()))
        self.vars = {}

        self.build_ui()
        self.load_students()

    # ---------------- UI ----------------

    def build_ui(self):

        top = ttk.Frame(self)
        top.pack(pady=10)

        ttk.Label(top, text="Section:").grid(row=0, column=0)
        combo = ttk.Combobox(top,
                             textvariable=self.section_var,
                             values=list(CLASSES.keys()),
                             state="readonly")
        combo.grid(row=0, column=1)
        combo.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        ttk.Label(top, text="Date:").grid(row=0, column=2)
        ttk.Entry(top, textvariable=self.date_var).grid(row=0, column=3)

        self.students_frame = ttk.LabelFrame(self, text="Mark Attendance", padding=10)
        self.students_frame.pack(fill="x", padx=15, pady=10)

        control_frame = ttk.Frame(self)
        control_frame.pack(pady=5)

        ttk.Button(control_frame,
                   text="Select All Present",
                   command=self.select_all).grid(row=0, column=0, padx=10)

        ttk.Button(control_frame,
                   text="Clear All (Absent)",
                   command=self.clear_all).grid(row=0, column=1, padx=10)

        ttk.Button(self, text="Save",
                   command=self.save_data).pack(pady=5)

        ttk.Button(self, text="Load",
                   command=self.load_data).pack()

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

        for widget in self.students_frame.winfo_children():
            widget.destroy()

        self.vars.clear()

        for i, student in enumerate(CLASSES[self.section_var.get()]):
            var = tk.IntVar(value=0)
            self.vars[student] = var

            ttk.Checkbutton(self.students_frame,
                            text=student,
                            variable=var).grid(row=i, column=0, sticky="w")

        self.update_stats()

    # ---------------- Select / Clear ----------------

    def select_all(self):
        for var in self.vars.values():
            var.set(1)
        self.update_stats()

    def clear_all(self):
        for var in self.vars.values():
            var.set(0)
        self.update_stats()

    # ---------------- Save ----------------

    def save_data(self):

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM attendance
            WHERE section=? AND att_date=?
        """, (self.section_var.get(), self.date_var.get()))

        present_count = 0
        total = len(self.vars)

        for student, var in self.vars.items():
            value = var.get()

            cur.execute("""
                INSERT INTO attendance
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
            SELECT student, present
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

        total = len(self.vars)
        present = sum(var.get() for var in self.vars.values())
        absent = total - present
        percent = (present / total) * 100 if total > 0 else 0

        self.result_label.config(
            text=f"Present: {present} | Absent: {absent} | Attendance: {percent:.1f}%"
        )


if __name__ == "__main__":
    create_db()
    app = AttendanceApp()
    app.mainloop()