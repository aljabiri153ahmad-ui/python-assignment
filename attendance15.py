import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v14.db"

CLASSES = {
    "Class-X": ["حسام", "ليلى", "رامي", "شهد"],
    "Class-Y": ["نور", "سيف", "رنا"]
}

def create_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance(
            class_name TEXT,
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

        self.title("Attendance System V14")
        self.geometry("800x600")

        self.class_var = tk.StringVar(value="Class-X")
        self.date_var = tk.StringVar(value=str(date.today()))

        self.build_ui()
        self.load_students()

    # ---------------- UI ----------------

    def build_ui(self):

        top = ttk.Frame(self)
        top.pack(pady=10)

        ttk.Label(top, text="Class:").grid(row=0, column=0)
        combo = ttk.Combobox(top,
                             textvariable=self.class_var,
                             values=list(CLASSES.keys()),
                             state="readonly")
        combo.grid(row=0, column=1)
        combo.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        ttk.Label(top, text="Date:").grid(row=0, column=2)
        ttk.Entry(top, textvariable=self.date_var).grid(row=0, column=3)

        self.listbox = tk.Listbox(self,
                                  selectmode=tk.MULTIPLE,
                                  height=8)
        self.listbox.pack(padx=15, pady=10, fill="x")

        ttk.Button(self, text="Save",
                   command=self.save_data).pack()

        ttk.Button(self, text="Load",
                   command=self.load_data).pack(pady=5)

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

        self.listbox.delete(0, tk.END)

        for student in CLASSES[self.class_var.get()]:
            self.listbox.insert(tk.END, student)

        self.update_stats_from_listbox()

    # ---------------- Save ----------------

    def save_data(self):

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM attendance
            WHERE class_name=? AND att_date=?
        """, (self.class_var.get(), self.date_var.get()))

        selected_indices = self.listbox.curselection()
        absent_students = [self.listbox.get(i) for i in selected_indices]

        total_students = CLASSES[self.class_var.get()]
        present_count = 0

        for student in total_students:
            if student in absent_students:
                status = "Absent"
            else:
                status = "Present"
                present_count += 1

            cur.execute("""
                INSERT INTO attendance
                VALUES (?, ?, ?, ?)
            """, (self.class_var.get(),
                  self.date_var.get(),
                  student,
                  status))

        conn.commit()
        conn.close()

        absent_count = len(total_students) - present_count
        percent = (present_count / len(total_students)) * 100 if total_students else 0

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
            SELECT student, status
            FROM attendance
            WHERE class_name=? AND att_date=?
        """, (self.class_var.get(), self.date_var.get()))

        rows = cur.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)

        self.update_stats_from_tree(rows)

    # ---------------- Statistics ----------------

    def update_stats_from_listbox(self):
        total = self.listbox.size()
        absent = len(self.listbox.curselection())
        present = total - absent
        percent = (present / total) * 100 if total > 0 else 0
        self.result_label.config(
            text=f"Present: {present} | Absent: {absent} | Attendance: {percent:.1f}%"
        )

    def update_stats_from_tree(self, rows):
        total = len(rows)
        present = sum(1 for r in rows if r[1] == "Present")
        absent = total - present
        percent = (present / total) * 100 if total > 0 else 0
        self.result_label.config(
            text=f"Present: {present} | Absent: {absent} | Attendance: {percent:.1f}%"
        )


if __name__ == "__main__":
    create_db()
    app = AttendanceApp()
    app.mainloop()