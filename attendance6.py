import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance_v7.db"

GROUPS = {
    "Class-Alpha": ["مالك", "ريما", "جاد", "تالا"],
    "Class-Beta": ["نورس", "راما", "سامر"]
}


def init_database():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance_table(
            group_name TEXT,
            att_date TEXT,
            student_name TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()


class AttendanceDoubleClick(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Attendance System V7 (Double Click)")
        self.geometry("850x600")

        self.group_var = tk.StringVar(value="Class-Alpha")
        self.date_var = tk.StringVar(value=str(date.today()))

        self.build_ui()
        self.load_students()

    # ---------------- UI ----------------

    def build_ui(self):

        top = ttk.LabelFrame(self, text="Session Info", padding=10)
        top.pack(fill="x", padx=15, pady=10)

        ttk.Label(top, text="Group:").grid(row=0, column=0)
        combo = ttk.Combobox(top,
                             textvariable=self.group_var,
                             values=list(GROUPS.keys()),
                             state="readonly")
        combo.grid(row=0, column=1)
        combo.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        ttk.Label(top, text="Date:").grid(row=0, column=2)
        ttk.Entry(top, textvariable=self.date_var).grid(row=0, column=3)

        self.tree = ttk.Treeview(self,
                                 columns=("student", "status"),
                                 show="headings",
                                 height=10)

        self.tree.heading("student", text="Student")
        self.tree.heading("status", text="Status")

        self.tree.pack(fill="both", expand=True, padx=15, pady=10)

        self.tree.bind("<Double-1>", self.toggle_status)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="Save",
                   command=self.save_data).grid(row=0, column=0, padx=10)

        ttk.Button(btn_frame, text="Load",
                   command=self.load_data).grid(row=0, column=1, padx=10)

        self.result_label = ttk.Label(self, text="", font=("Arial", 11, "bold"))
        self.result_label.pack(pady=5)

    # ---------------- Load Students ----------------

    def load_students(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        students = GROUPS.get(self.group_var.get(), [])

        for student in students:
            self.tree.insert("", "end", values=(student, "Present"))

        self.update_statistics()

    # ---------------- Toggle ----------------

    def toggle_status(self, event):

        selected = self.tree.selection()
        if not selected:
            return

        item = selected[0]
        student, status = self.tree.item(item, "values")

        new_status = "Absent" if status == "Present" else "Present"

        self.tree.item(item, values=(student, new_status))

        self.update_statistics()

    # ---------------- Save ----------------

    def save_data(self):

        group = self.group_var.get()
        att_date = self.date_var.get()

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM attendance_table
            WHERE group_name=? AND att_date=?
        """, (group, att_date))

        for item in self.tree.get_children():
            student, status = self.tree.item(item, "values")

            cur.execute("""
                INSERT INTO attendance_table
                VALUES (?, ?, ?, ?)
            """, (group, att_date, student, status))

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
            SELECT student_name, status
            FROM attendance_table
            WHERE group_name=? AND att_date=?
        """, (self.group_var.get(), self.date_var.get()))

        rows = cur.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)

        self.update_statistics()

    # ---------------- Statistics ----------------

    def update_statistics(self):

        total = len(self.tree.get_children())
        present = 0

        for item in self.tree.get_children():
            _, status = self.tree.item(item, "values")
            if status == "Present":
                present += 1

        absent = total - present
        percent = (present / total) * 100 if total > 0 else 0

        self.result_label.config(
            text=f"Present: {present} | Absent: {absent} | Attendance Rate: {percent:.1f}%"
        )


if __name__ == "__main__":
    init_database()
    app = AttendanceDoubleClick()
    app.mainloop()