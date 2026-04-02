import sqlite3
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox


class Student:
    def __init__(self, first_name, last_name, patronymic, student_group, grade):
        self.first_name = first_name
        self.last_name = last_name
        self.patronymic = patronymic
        self.student_group = student_group
        self.grade = grade

    def average_grade(self):
        if not self.grade:
            return 0
        return sum(self.grade) / len(self.grade)


class StudentDB:
    def __init__(self):
        self.conn = sqlite3.connect('resource/students.db')
        self.create_table()

    def create_table(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY,
                    first_name TEXT,
                    last_name TEXT,
                    patronymic TEXT,
                    student_group TEXT,
                    grade TEXT
                )
            """)

    def add_student(self, student):
        with self.conn:
            self.conn.execute("""
                INSERT INTO students (first_name, last_name, patronymic, student_group, grade)
                VALUES (?, ?, ?, ?, ?)
            """, (student.first_name, student.last_name, student.patronymic,
                  student.student_group, ','.join(map(str, student.grade))))

    def get_all_students(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM students")
        return cursor.fetchall()

    def get_student(self, student_id):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
        return cursor.fetchone()

    def update_student(self, student_id, student):
        with self.conn:
            self.conn.execute("""
                UPDATE students 
                SET first_name = ?, last_name = ?, patronymic = ?, student_group = ?, grade = ? 
                WHERE id = ?
            """, (student.first_name, student.last_name, student.patronymic,
                  student.student_group, ','.join(map(str, student.grade)), student_id))

    def delete_student(self, student_id):
        with self.conn:
            self.conn.execute("DELETE FROM students WHERE id = ?", (student_id,))

    def get_students_by_group(self, group):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM students WHERE student_group = ?", (group,))
        return cursor.fetchall()


class StudentApp:
    def __init__(self, root):
        self.db = StudentDB()
        self.root = root
        self.root.title("Система управления студентами")
        self.root.geometry("700x500")
        self.create_widgets()
        self.load_students()

    def create_widgets(self):
        columns = ('id', 'first_name', 'last_name', 'patronymic', 'student_group', 'grade')
        self.tree = ttk.Treeview(self.root, columns=columns, show='headings')

        self.tree.heading('id', text='ID')
        self.tree.heading('first_name', text='Имя')
        self.tree.heading('last_name', text='Фамилия')
        self.tree.heading('patronymic', text='Отчество')
        self.tree.heading('student_group', text='Группа')
        self.tree.heading('grade', text='Оценки')

        self.tree.column('id', width=50, anchor=tk.CENTER)
        self.tree.column('first_name', width=120)
        self.tree.column('last_name', width=120)
        self.tree.column('patronymic', width=120)
        self.tree.column('student_group', width=80, anchor=tk.CENTER)
        self.tree.column('grade', width=150)

        self.tree.bind("<Double-1>", lambda e: self.view_student())

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="Добавить", command=self.add_student).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Редактировать", command=self.update_student).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Удалить", command=self.delete_student).pack(side=tk.LEFT, padx=5)

        ttk.Button(button_frame, text="Просмотреть студента", command=self.view_student).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Средний балл группы", command=self.view_group_average).pack(side=tk.LEFT, padx=5)

    def load_students(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        students = self.db.get_all_students()
        for student in students:
            grades_str = ', '.join(student[5].split(',')) if student[5] else ''
            display_values = (student[0], student[1], student[2], student[3], student[4], grades_str)
            self.tree.insert('', tk.END, values=display_values)

    def add_student(self):
        first_name = simpledialog.askstring("Имя", "Введите имя:")
        if not first_name: return
        last_name = simpledialog.askstring("Фамилия", "Введите фамилию:")
        if not last_name: return
        patronymic = simpledialog.askstring("Отчество", "Введите отчество:")
        if not patronymic: return
        student_group = simpledialog.askstring("Группа", "Введите группу:")
        if not student_group: return

        grades_input = simpledialog.askstring("Оценки", "Введите оценки через запятую:")
        grades = []
        if grades_input:
            grades = list(map(float, grades_input.split(',')))

        new_student = Student(first_name, last_name, patronymic, student_group, grades)
        self.db.add_student(new_student)
        self.load_students()
        messagebox.showinfo("Успех", "Студент добавлен!")

    def update_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите студента")
            return
        student_id = self.tree.item(selected[0], 'values')[0]
        student_data = self.db.get_student(student_id)

        first_name = simpledialog.askstring("Имя", "Новое имя:", initialvalue=student_data[1])
        if not first_name: return
        last_name = simpledialog.askstring("Фамилия", "Новая фамилия:", initialvalue=student_data[2])
        if not last_name: return
        patronymic = simpledialog.askstring("Отчество", "Новое отчество:", initialvalue=student_data[3])
        if not patronymic: return
        student_group = simpledialog.askstring("Группа", "Новая группа:", initialvalue=student_data[4])
        if not student_group: return

        grades_input = simpledialog.askstring("Оценки", "Новые оценки:", initialvalue=student_data[5])

        grades = []
        if grades_input:
            grades = list(map(float, grades_input.split(',')))

        updated_student = Student(first_name, last_name, patronymic, student_group, grades)
        self.db.update_student(student_id, updated_student)
        self.load_students()
        messagebox.showinfo("Успех", "Данные обновлены!")

    def delete_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите студента")
            return
        if messagebox.askyesno("Подтверждение", "Удалить студента?"):
            student_id = self.tree.item(selected[0], 'values')[0]
            self.db.delete_student(student_id)
            self.load_students()
            messagebox.showinfo("Успех", "Студент удален!")

    def view_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ошибка", "Выберите студента")
            return

        student_id = self.tree.item(selected[0], 'values')[0]
        data = self.db.get_student(student_id)

        grades_list = list(map(float, data[5].split(','))) if data[5] else []

        avg_grade = sum(grades_list) / len(grades_list) if grades_list else 0.0

        info_text = (
            f"ID: {data[0]}\n"
            f"ФИО: {data[1]} {data[2]} {data[3]}\n"
            f"Группа: {data[4]}\n"
            f"Оценки: {', '.join(map(str, grades_list))}\n"
            f"Средний балл: {avg_grade:.2f}"
        )

        messagebox.showinfo("Информация о студенте", info_text)

    def view_group_average(self):
        group = simpledialog.askstring("Группа", "Введите название группы:")
        if not group: return

        students_data = self.db.get_students_by_group(group)

        if not students_data:
            messagebox.showinfo("Результат", f"В группе '{group}' нет студентов.")
            return

        total_avg_sum = 0.0
        count_students_with_grades = 0

        for data in students_data:
            grades_list = list(map(float, data[5].split(','))) if data[5] else []
            if grades_list:
                total_avg_sum += sum(grades_list) / len(grades_list)
                count_students_with_grades += 1

        group_average = total_avg_sum / count_students_with_grades if count_students_with_grades > 0 else 0.0

        messagebox.showinfo("Средний балл группы",
                            f"Средний балл студентов в группе '{group}': {group_average:.2f}")

if __name__ == '__main__':
    root = tk.Tk()
    app = StudentApp(root)
    root.mainloop()