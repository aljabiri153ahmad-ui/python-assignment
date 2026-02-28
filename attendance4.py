import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v4.db"

SECTIONS = {
    "Class-X": ["حسن", "ديما", "طارق", "ميرا"],
    "Class-Y": ["يوسف", "سلمى", "نادر"]
}

def create_database():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance_records(
            section TEXT,
            att_date TEXT,
            student TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()


class AttendanceProgram(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Attendance System V4")
        self.geometry("900x600")

        self.section_var = tk.StringVar(value="Class-X")
        self.date_var = tk.StringVar(value=str(date.today()))
        self.status_inputs = {}

        self.build_ui()
        self.load_students()

    # ---------------- UI ----------------

    def build_ui(self):

        top = ttk.LabelFrame(self, text="Session Data", padding=10)
        top.pack(fill="x", padx=15, pady=10)

        ttk.Label(top, text="Section:").grid(row=0, column=0)
        sec_box = ttk.Combobox(top,
                               textvariable=self.section_var,
                               values=list(SECTIONS.keys()),
                               state="readonly")
        sec_box.grid(row=0, column=1)
        sec_box.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        ttk.Label(top, text="Date:").grid(row=0, column=2)
        ttk.Entry(top, textvariable=self.date_var).grid(row=0, column=3)

        self.students_frame = ttk.LabelFrame(self, text="Select Status", padding=10)
        self.students_frame.pack(fill="x", padx=15, pady=5)

        buttons_frame = ttk.Frame(self)
        buttons_frame.pack(pady=10)

        ttk.Button(buttons_frame, text="Save",
                   command=self.save_data).grid(row=0, column=0, padx=10)

        ttk.Button(buttons_frame, text="Search by Date",
                   command=self.search_by_date).grid(row=0, column=1, padx=10)

        ttk.Button(buttons_frame, text="Search by Section",
                   command=self.search_by_section).grid(row=0, column=2, padx=10)

        report_frame = ttk.LabelFrame(self, text="Daily Report", padding=10)
        report_frame.pack(fill="both", expand=True, padx=15, pady=5)

        self.report_text = tk.Text(report_frame)
        self.report_text.pack(fill="both", expand=True)

    # ---------------- Load Students ----------------

    def load_students(self):

        for widget in self.students_frame.winfo_children():
            widget.destroy()

        self.status_inputs.clear()

        students = SECTIONS.get(self.section_var.get(), [])

        for i, student in enumerate(students):
            ttk.Label(self.students_frame, text=student).grid(row=i, column=0, padx=10, pady=5)

            combo = ttk.Combobox(self.students_frame,
                                 values=["Present", "Absent"],
                                 state="readonly",
                                 width=10)
            combo.set("Present")
            combo.grid(row=i, column=1)

            self.status_inputs[student] = combo

    # ---------------- Save ----------------

    def save_data(self):

        section = self.section_var.get()
        att_date = self.date_var.get()

        if section == "" or att_date == "":
            messagebox.showerror("Error", "Missing data.")
            return

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        # حذف القديم لنفس اليوم والصف
        cur.execute("""
            DELETE FROM attendance_records
            WHERE section=? AND att_date=?
        """, (section, att_date))

        for student, combo in self.status_inputs.items():
            cur.execute("""
                INSERT INTO attendance_records
                VALUES (?, ?, ?, ?)
            """, (section, att_date, student, combo.get()))

        conn.commit()
        conn.close()

        messagebox.showinfo("Saved", "Attendance saved successfully.")

    # ---------------- Search by Date ----------------

    def search_by_date(self):

        self.report_text.delete("1.0", tk.END)

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT section, student, status
            FROM attendance_records
            WHERE att_date=?
        """, (self.date_var.get(),))

        rows = cur.fetchall()
        conn.close()

        self.generate_report(rows)

    # ---------------- Search by Section ----------------

    def search_by_section(self):

        self.report_text.delete("1.0", tk.END)

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT section, student, status
            FROM attendance_records
            WHERE section=?
        """, (self.section_var.get(),))

        rows = cur.fetchall()
        conn.close()

        self.generate_report(rows)

    # ---------------- Report ----------------

    def generate_report(self, rows):

        if not rows:
            self.report_text.insert(tk.END, "No records found.\n")
            return

        present = sum(1 for r in rows if r[2] == "Present")
        total = len(rows)
        absent = total - present

        percent = (present / total) * 100 if total > 0 else 0

        self.report_text.insert(tk.END, "----- Attendance Report -----\n\n")

        for r in rows:
            self.report_text.insert(tk.END,
                                    f"Section: {r[0]} | Student: {r[1]} | Status: {r[2]}\n")

        self.report_text.insert(tk.END, "\n----------------------------\n")
        self.report_text.insert(tk.END,
                                f"Total Students: {total}\nPresent: {present}\nAbsent: {absent}\nAttendance Rate: {percent:.1f}%\n")


if __name__ == "__main__":
    create_database()
    app = AttendanceProgram()
    app.mainloop()