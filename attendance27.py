import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v26.db"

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

        self.title("Attendance System V26 (Sequential Mode)")
        self.geometry("800x500")

        self.section_var = tk.StringVar(value="Class-A")
        self.date_var = tk.StringVar(value=str(date.today()))

        self.students = []
        self.current_index = 0
        self.results = {}

        self.build_ui()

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

        ttk.Label(top, text="Date:").grid(row=0, column=2)
        ttk.Entry(top, textvariable=self.date_var).grid(row=0, column=3)

        ttk.Button(top, text="Start",
                   command=self.start_session).grid(row=0, column=4, padx=10)

        self.student_label = tk.Label(self,
                                      text="Press Start",
                                      font=("Arial", 22, "bold"))
        self.student_label.pack(pady=40)

        btn_frame = ttk.Frame(self)
        btn_frame.pack()

        ttk.Button(btn_frame,
                   text="Present",
                   command=lambda: self.mark("Present"),
                   width=15).grid(row=0, column=0, padx=20)

        ttk.Button(btn_frame,
                   text="Absent",
                   command=lambda: self.mark("Absent"),
                   width=15).grid(row=0, column=1, padx=20)

        ttk.Button(self, text="Save",
                   command=self.save_data).pack(pady=20)

        self.result_label = ttk.Label(self, text="")
        self.result_label.pack()

    # ---------------- Start Session ----------------

    def start_session(self):

        self.students = CLASSES[self.section_var.get()]
        self.current_index = 0
        self.results = {}

        if self.students:
            self.student_label.config(text=self.students[0])

    # ---------------- Mark ----------------

    def mark(self, status):

        if self.current_index >= len(self.students):
            return

        student = self.students[self.current_index]
        self.results[student] = status

        self.current_index += 1

        if self.current_index < len(self.students):
            self.student_label.config(text=self.students[self.current_index])
        else:
            self.student_label.config(text="Finished")
            self.update_stats()

    # ---------------- Save ----------------

    def save_data(self):

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM attendance
            WHERE section=? AND att_date=?
        """, (self.section_var.get(), self.date_var.get()))

        for student, status in self.results.items():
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

    # ---------------- Statistics ----------------

    def update_stats(self):

        total = len(self.results)
        present = sum(1 for s in self.results.values() if s == "Present")
        absent = total - present
        percent = (present / total) * 100 if total > 0 else 0

        self.result_label.config(
            text=f"Present: {present} | Absent: {absent} | Attendance: {percent:.1f}%"
        )


if __name__ == "__main__":
    create_db()
    app = AttendanceApp()
    app.mainloop()