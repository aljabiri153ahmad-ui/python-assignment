import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_FILE = "attendance_v3.db"

CLASSES_DATA = {
    "Grade-10": ["ياسر", "لين", "تميم", "رهف"],
    "Grade-11": ["سيف", "مها", "آدم"]
}

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS daily_attendance(
            class_name TEXT,
            att_date TEXT,
            student_name TEXT,
            is_present INTEGER,
            PRIMARY KEY(class_name, att_date, student_name)
        )
    """)
    conn.commit()
    conn.close()


class AttendanceApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Attendance System V3")
        self.geometry("850x600")

        self.class_var = tk.StringVar(value="Grade-10")
        self.date_var = tk.StringVar(value=str(date.today()))

        self.student_buttons = {}
        self.student_states = {}

        self.build_ui()
        self.load_students()

    # ------------------ UI ------------------

    def build_ui(self):

        header = ttk.LabelFrame(self, text="Session Settings", padding=10)
        header.pack(fill="x", padx=15, pady=10)

        ttk.Label(header, text="Class:").grid(row=0, column=0, padx=5)
        combo = ttk.Combobox(header,
                             textvariable=self.class_var,
                             values=list(CLASSES_DATA.keys()),
                             state="readonly",
                             width=15)
        combo.grid(row=0, column=1)
        combo.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        ttk.Label(header, text="Date:").grid(row=0, column=2, padx=5)
        ttk.Entry(header, textvariable=self.date_var, width=15).grid(row=0, column=3)

        self.students_frame = ttk.LabelFrame(self, text="Click to Toggle Status", padding=10)
        self.students_frame.pack(fill="x", padx=15, pady=5)

        action_frame = ttk.Frame(self)
        action_frame.pack(pady=10)

        ttk.Button(action_frame, text="Save Attendance",
                   command=self.save_attendance).grid(row=0, column=0, padx=10)

        ttk.Button(action_frame, text="Load Record",
                   command=self.load_records).grid(row=0, column=1, padx=10)

        self.stats_label = ttk.Label(self, text="", font=("Arial", 11, "bold"))
        self.stats_label.pack(pady=5)

        table_frame = ttk.LabelFrame(self, text="Daily Record", padding=10)
        table_frame.pack(fill="both", expand=True, padx=15, pady=5)

        self.tree = ttk.Treeview(table_frame,
                                 columns=("student", "present"),
                                 show="headings")

        self.tree.heading("student", text="Student")
        self.tree.heading("present", text="Present (1/0)")

        self.tree.pack(fill="both", expand=True)

    # ------------------ Load Students ------------------

    def load_students(self):

        for widget in self.students_frame.winfo_children():
            widget.destroy()

        self.student_buttons.clear()
        self.student_states.clear()

        students = CLASSES_DATA.get(self.class_var.get(), [])

        for i, student in enumerate(students):

            self.student_states[student] = True  # default Present

            btn = tk.Button(self.students_frame,
                            text=f"{student} - Present",
                            bg="green",
                            fg="white",
                            width=25,
                            command=lambda s=student: self.toggle_status(s))

            btn.grid(row=i, column=0, pady=5)

            self.student_buttons[student] = btn

    # ------------------ Toggle Logic ------------------

    def toggle_status(self, student):

        current = self.student_states[student]
        self.student_states[student] = not current

        btn = self.student_buttons[student]

        if self.student_states[student]:
            btn.config(text=f"{student} - Present",
                       bg="green")
        else:
            btn.config(text=f"{student} - Absent",
                       bg="red")

    # ------------------ Save ------------------

    def save_attendance(self):

        class_name = self.class_var.get()
        att_date = self.date_var.get()

        if class_name == "" or att_date == "":
            messagebox.showerror("Error", "Please complete all fields.")
            return

        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()

        present_count = 0
        total = len(self.student_states)

        for student, state in self.student_states.items():

            cur.execute("""
                INSERT OR REPLACE INTO daily_attendance
                VALUES (?, ?, ?, ?)
            """, (class_name, att_date, student, int(state)))

            if state:
                present_count += 1

        conn.commit()
        conn.close()

        absent_count = total - present_count
        percent = (present_count / total) * 100 if total > 0 else 0

        self.stats_label.config(
            text=f"Present: {present_count} | Absent: {absent_count} | Attendance Rate: {percent:.1f}%"
        )

        messagebox.showinfo("Saved", "Attendance updated successfully.")

    # ------------------ Load Records ------------------

    def load_records(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()

        cur.execute("""
            SELECT student_name, is_present
            FROM daily_attendance
            WHERE class_name=? AND att_date=?
        """, (self.class_var.get(), self.date_var.get()))

        rows = cur.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)


if __name__ == "__main__":
    init_db()
    app = AttendanceApp()
    app.mainloop()