import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v2.db"

GROUPS = {
    "Section-A": ["رامي", "جود", "ميس", "سارة"],
    "Section-B": ["محمد", "لانا", "كريم"]
}

def setup_database():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance_data(
            group_name TEXT,
            record_date TEXT,
            student TEXT,
            present INTEGER
        )
    """)
    conn.commit()
    conn.close()


class AttendanceApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Attendance System V2")
        self.geometry("820x560")

        self.group_var = tk.StringVar(value="Section-A")
        self.date_var = tk.StringVar(value=str(date.today()))
        self.check_vars = {}

        self.build_ui()
        self.load_students()

    # ---------------- UI ----------------

    def build_ui(self):

        header = ttk.LabelFrame(self, text="Session Details", padding=10)
        header.pack(fill="x", padx=15, pady=10)

        ttk.Label(header, text="Group:").grid(row=0, column=0, padx=5)
        combo = ttk.Combobox(header,
                             textvariable=self.group_var,
                             values=list(GROUPS.keys()),
                             state="readonly",
                             width=15)
        combo.grid(row=0, column=1)
        combo.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        ttk.Label(header, text="Date:").grid(row=0, column=2, padx=5)
        ttk.Entry(header, textvariable=self.date_var, width=15).grid(row=0, column=3)

        self.students_frame = ttk.LabelFrame(self, text="Mark Students", padding=10)
        self.students_frame.pack(fill="x", padx=15, pady=5)

        action_frame = ttk.Frame(self)
        action_frame.pack(pady=10)

        ttk.Button(action_frame, text="Save Record",
                   command=self.save_record).grid(row=0, column=0, padx=10)

        ttk.Button(action_frame, text="Load Record",
                   command=self.load_record).grid(row=0, column=1, padx=10)

        self.stats_label = ttk.Label(self, text="", font=("Arial", 11, "bold"))
        self.stats_label.pack(pady=5)

        table_frame = ttk.LabelFrame(self, text="Attendance Record", padding=10)
        table_frame.pack(fill="both", expand=True, padx=15, pady=5)

        self.tree = ttk.Treeview(table_frame,
                                 columns=("student", "present"),
                                 show="headings")

        self.tree.heading("student", text="Student")
        self.tree.heading("present", text="Present (1=Yes,0=No)")

        self.tree.column("student", width=250, anchor="center")
        self.tree.column("present", width=150, anchor="center")

        self.tree.pack(fill="both", expand=True)

    # ---------------- Load Students ----------------

    def load_students(self):

        for widget in self.students_frame.winfo_children():
            widget.destroy()

        self.check_vars.clear()

        students = GROUPS.get(self.group_var.get(), [])

        ttk.Label(self.students_frame, text="Student Name", width=25).grid(row=0, column=0)
        ttk.Label(self.students_frame, text="Present?").grid(row=0, column=1)

        for i, student in enumerate(students, start=1):
            var = tk.IntVar(value=1)  # 1 = Present
            self.check_vars[student] = var

            ttk.Label(self.students_frame, text=student).grid(row=i, column=0, pady=5)
            ttk.Checkbutton(self.students_frame,
                            variable=var).grid(row=i, column=1)

    # ---------------- Save ----------------

    def save_record(self):

        group = self.group_var.get()
        record_date = self.date_var.get()

        if group == "" or record_date == "":
            messagebox.showerror("Error", "Please complete all fields.")
            return

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        # حذف القديم لنفس اليوم (تحديث)
        cur.execute("""
            DELETE FROM attendance_data
            WHERE group_name=? AND record_date=?
        """, (group, record_date))

        present_count = 0
        total = len(self.check_vars)

        for student, var in self.check_vars.items():
            value = var.get()
            cur.execute("""
                INSERT INTO attendance_data
                VALUES (?, ?, ?, ?)
            """, (group, record_date, student, value))

            if value == 1:
                present_count += 1

        conn.commit()
        conn.close()

        absent_count = total - present_count

        percent = (present_count / total) * 100 if total > 0 else 0

        self.stats_label.config(
            text=f"Present: {present_count} | Absent: {absent_count} | Attendance Rate: {percent:.1f}%"
        )

        messagebox.showinfo("Saved", "Record saved successfully.")

    # ---------------- Load Record ----------------

    def load_record(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT student, present
            FROM attendance_data
            WHERE group_name=? AND record_date=?
        """, (self.group_var.get(), self.date_var.get()))

        rows = cur.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)


if __name__ == "__main__":
    setup_database()
    app = AttendanceApp()
    app.mainloop()