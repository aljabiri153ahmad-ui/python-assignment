import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v21.db"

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

        self.title("Attendance System V21")
        self.geometry("950x650")

        self.section_var = tk.StringVar(value="Class-A")
        self.date_var = tk.StringVar(value=str(date.today()))
        self.student_status = {}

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

        self.cards_frame = tk.Frame(self)
        self.cards_frame.pack(padx=15, pady=10, fill="both")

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

        for widget in self.cards_frame.winfo_children():
            widget.destroy()

        self.student_status.clear()

        students = CLASSES[self.section_var.get()]

        for i, student in enumerate(students):

            frame = tk.Frame(self.cards_frame, bd=2, relief="ridge", padx=10, pady=5)
            frame.grid(row=i // 2, column=i % 2, padx=10, pady=10)

            tk.Label(frame, text=student, font=("Arial", 12, "bold")).pack()

            btn_frame = tk.Frame(frame)
            btn_frame.pack(pady=5)

            tk.Button(btn_frame, text="Present",
                      command=lambda s=student, f=frame: self.set_status(s, "Present", f)
                      ).pack(side="left", padx=5)

            tk.Button(btn_frame, text="Absent",
                      command=lambda s=student, f=frame: self.set_status(s, "Absent", f)
                      ).pack(side="left", padx=5)

            self.student_status[student] = "Absent"
            frame.config(bg="red")

        self.update_stats()

    # ---------------- Set Status ----------------

    def set_status(self, student, status, frame):

        self.student_status[student] = status

        if status == "Present":
            frame.config(bg="lightgreen")
        else:
            frame.config(bg="lightcoral")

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