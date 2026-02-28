import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v6.db"

SECTIONS = {
    "Group-1": ["آية", "بشار", "تمارا", "زياد"],
    "Group-2": ["رهام", "سالم", "نورا"]
}


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance_entries(
            section TEXT,
            att_date TEXT,
            student TEXT,
            present INTEGER
        )
    """)
    conn.commit()
    conn.close()


class AttendanceEntryApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Attendance System V6 (Entry)")
        self.geometry("850x600")

        self.section_var = tk.StringVar(value="Group-1")
        self.date_var = tk.StringVar(value=str(date.today()))
        self.entry_vars = {}

        self.build_ui()
        self.load_students()

    # ---------------- UI ----------------

    def build_ui(self):

        header = ttk.LabelFrame(self, text="Session Settings", padding=10)
        header.pack(fill="x", padx=15, pady=10)

        ttk.Label(header, text="Section:").grid(row=0, column=0)
        combo = ttk.Combobox(header,
                             textvariable=self.section_var,
                             values=list(SECTIONS.keys()),
                             state="readonly")
        combo.grid(row=0, column=1)
        combo.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        ttk.Label(header, text="Date:").grid(row=0, column=2)
        ttk.Entry(header, textvariable=self.date_var).grid(row=0, column=3)

        self.students_frame = ttk.LabelFrame(self, text="Enter 1=Present / 0=Absent", padding=10)
        self.students_frame.pack(fill="x", padx=15, pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="Save",
                   command=self.save_data).grid(row=0, column=0, padx=10)

        ttk.Button(btn_frame, text="Load",
                   command=self.load_data).grid(row=0, column=1, padx=10)

        self.result_label = ttk.Label(self, text="", font=("Arial", 11, "bold"))
        self.result_label.pack(pady=5)

        table_frame = ttk.LabelFrame(self, text="Daily Record", padding=10)
        table_frame.pack(fill="both", expand=True, padx=15, pady=5)

        self.tree = ttk.Treeview(table_frame,
                                 columns=("student", "present"),
                                 show="headings")

        self.tree.heading("student", text="Student")
        self.tree.heading("present", text="Present (1/0)")

        self.tree.pack(fill="both", expand=True)

    # ---------------- Load Students ----------------

    def load_students(self):

        for widget in self.students_frame.winfo_children():
            widget.destroy()

        self.entry_vars.clear()

        students = SECTIONS.get(self.section_var.get(), [])

        for i, student in enumerate(students):
            ttk.Label(self.students_frame, text=student).grid(row=i, column=0, padx=10, pady=5)

            var = tk.StringVar(value="1")
            entry = ttk.Entry(self.students_frame, textvariable=var, width=5)
            entry.grid(row=i, column=1)

            self.entry_vars[student] = var

    # ---------------- Save ----------------

    def save_data(self):

        section = self.section_var.get()
        att_date = self.date_var.get()

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        # حذف القديم لنفس اليوم والصف
        cur.execute("""
            DELETE FROM attendance_entries
            WHERE section=? AND att_date=?
        """, (section, att_date))

        present_count = 0
        total = len(self.entry_vars)

        for student, var in self.entry_vars.items():
            value = var.get()

            if value not in ["0", "1"]:
                messagebox.showerror("Input Error",
                                     f"Invalid value for {student}. Use 1 or 0.")
                conn.close()
                return

            int_value = int(value)

            cur.execute("""
                INSERT INTO attendance_entries
                VALUES (?, ?, ?, ?)
            """, (section, att_date, student, int_value))

            if int_value == 1:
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
            FROM attendance_entries
            WHERE section=? AND att_date=?
        """, (self.section_var.get(), self.date_var.get()))

        rows = cur.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)


if __name__ == "__main__":
    init_db()
    app = AttendanceEntryApp()
    app.mainloop()