import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "attendance.db"

STUDENTS_BY_CLASS = {
    "10-A": ["أحمد", "محمود", "ليان"],
    "10-B": ["نور", "ريم"]
}

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            class_name TEXT,
            att_date TEXT,
            student_name TEXT,
            status TEXT,
            UNIQUE(class_name, att_date, student_name)
        )
    """)
    conn.commit()
    conn.close()


class AttendanceApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("تطبيق تتبع الحضور")
        self.geometry("700x500")
        self.resizable(False, False)

        self.class_var = tk.StringVar(value="10-A")
        self.date_var = tk.StringVar(value=str(date.today()))
        self.status_vars = {}

        self.create_ui()
        self.load_students()

    def create_ui(self):
        top_frame = ttk.LabelFrame(self, text="معلومات الحصة", padding=10)
        top_frame.pack(fill="x", padx=15, pady=10)

        ttk.Label(top_frame, text="الصف:").grid(row=0, column=0, padx=5)
        self.class_combo = ttk.Combobox(
            top_frame,
            textvariable=self.class_var,
            values=list(STUDENTS_BY_CLASS.keys()),
            state="readonly",
            width=10
        )
        self.class_combo.grid(row=0, column=1, padx=5)
        self.class_combo.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        ttk.Label(top_frame, text="التاريخ:").grid(row=0, column=2, padx=5)
        ttk.Entry(top_frame, textvariable=self.date_var, width=15).grid(row=0, column=3, padx=5)

        students_frame_container = ttk.LabelFrame(self, text="تسجيل الحضور", padding=10)
        students_frame_container.pack(fill="x", padx=15, pady=5)

        self.students_frame = ttk.Frame(students_frame_container)
        self.students_frame.pack()

        button_frame = ttk.Frame(self)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="حفظ", width=15,
                   command=self.save_attendance).grid(row=0, column=0, padx=10)

        ttk.Button(button_frame, text="عرض السجل", width=15,
                   command=self.show_records).grid(row=0, column=1, padx=10)

        self.result_label = ttk.Label(self, text="", font=("Arial", 11, "bold"))
        self.result_label.pack(pady=5)

        table_frame = ttk.LabelFrame(self, text="سجل الحضور", padding=10)
        table_frame.pack(fill="both", expand=True, padx=15, pady=5)

        self.tree = ttk.Treeview(
            table_frame,
            columns=("student", "status"),
            show="headings",
            height=8
        )

        self.tree.heading("student", text="الطالب")
        self.tree.heading("status", text="الحالة")

        self.tree.column("student", width=250, anchor="center")
        self.tree.column("status", width=100, anchor="center")

        self.tree.pack(fill="both", expand=True)

    def load_students(self):
        for widget in self.students_frame.winfo_children():
            widget.destroy()

        self.status_vars.clear()

        students = STUDENTS_BY_CLASS.get(self.class_var.get(), [])

        ttk.Label(self.students_frame, text="الطالب", width=20).grid(row=0, column=0)
        ttk.Label(self.students_frame, text="الحالة").grid(row=0, column=1)

        for i, student in enumerate(students, start=1):
            var = tk.StringVar(value="حاضر")
            self.status_vars[student] = var

            ttk.Label(self.students_frame, text=student).grid(row=i, column=0, pady=4)

            status_frame = ttk.Frame(self.students_frame)
            status_frame.grid(row=i, column=1)

            ttk.Radiobutton(status_frame, text="حاضر",
                            variable=var, value="حاضر").pack(side="left", padx=5)

            ttk.Radiobutton(status_frame, text="غائب",
                            variable=var, value="غائب").pack(side="left", padx=5)

    def save_attendance(self):
        class_name = self.class_var.get()
        att_date = self.date_var.get()

        if class_name == "" or att_date == "":
            messagebox.showerror("خطأ", "يرجى إدخال جميع البيانات")
            return

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute(
            "DELETE FROM attendance WHERE class_name=? AND att_date=?",
            (class_name, att_date)
        )

        present_count = 0

        for student, var in self.status_vars.items():
            status = var.get()

            cur.execute(
                "INSERT INTO attendance VALUES (?, ?, ?, ?)",
                (class_name, att_date, student, status)
            )

            if status == "حاضر":
                present_count += 1

        conn.commit()
        conn.close()

        total = len(self.status_vars)
        percentage = (present_count / total) * 100 if total > 0 else 0

        self.result_label.config(text=f"نسبة الحضور: {percentage:.1f}%")

        messagebox.showinfo("تم", "تم حفظ الحضور بنجاح")

    def show_records(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        class_name = self.class_var.get()
        att_date = self.date_var.get()

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT student_name, status
            FROM attendance
            WHERE class_name=? AND att_date=?
        """, (class_name, att_date))

        rows = cur.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", "end", values=row)


if __name__ == "__main__":
    init_db()
    app = AttendanceApp()
    app.mainloop()