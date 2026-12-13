import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection


class CourseSystem:

    def __init__(self, parent=None):

        # =====================================================
        # WINDOW
        # =====================================================

        if parent is not None:
            self.root = tk.Toplevel(parent)
        else:
            self.root = tk.Tk()

        self.root.title("Course Management System")
        self.root.geometry("1150x700")
        self.root.configure(bg="#F4F6F7")
        self.root.minsize(1000, 650)

        # =====================================================
        # DATABASE
        # =====================================================

        try:

            self.conn = get_connection()

            if self.conn is None:

                messagebox.showerror(
                    "Database Error",
                    "Database connection failed."
                )

                self.root.destroy()
                return

            self.cursor = self.conn.cursor()

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

            self.root.destroy()
            return

        # =====================================================
        # CREATE / UPDATE TABLE
        # =====================================================

        self.create_courses_table()

        # =====================================================
        # HEADER
        # =====================================================

        header = tk.Frame(
            self.root,
            bg="#173B57",
            height=80
        )

        header.pack(
            fill="x"
        )

        title = tk.Label(
            header,
            text="COURSE MANAGEMENT SYSTEM",
            font=("Arial", 22, "bold"),
            bg="#173B57",
            fg="white"
        )

        title.pack(
            pady=22
        )

        # =====================================================
        # FORM FRAME
        # =====================================================

        form = tk.LabelFrame(
            self.root,
            text="Course Information",
            font=("Arial", 12, "bold"),
            bg="#F4F6F7",
            padx=15,
            pady=15
        )

        form.pack(
            fill="x",
            padx=25,
            pady=20
        )

        # =====================================================
        # COURSE ID
        # =====================================================

        tk.Label(
            form,
            text="Course ID",
            font=("Arial", 10, "bold"),
            bg="#F4F6F7"
        ).grid(
            row=0,
            column=0,
            padx=8,
            pady=8,
            sticky="w"
        )

        self.course_id_entry = tk.Entry(
            form,
            width=22,
            font=("Arial", 10)
        )

        self.course_id_entry.grid(
            row=0,
            column=1,
            padx=8,
            pady=8
        )

        # =====================================================
        # COURSE NAME
        # =====================================================

        tk.Label(
            form,
            text="Course Name",
            font=("Arial", 10, "bold"),
            bg="#F4F6F7"
        ).grid(
            row=0,
            column=2,
            padx=8,
            pady=8,
            sticky="w"
        )

        self.course_name_entry = tk.Entry(
            form,
            width=22,
            font=("Arial", 10)
        )

        self.course_name_entry.grid(
            row=0,
            column=3,
            padx=8,
            pady=8
        )

        # =====================================================
        # DURATION
        # =====================================================

        tk.Label(
            form,
            text="Duration",
            font=("Arial", 10, "bold"),
            bg="#F4F6F7"
        ).grid(
            row=0,
            column=4,
            padx=8,
            pady=8,
            sticky="w"
        )

        self.duration_entry = tk.Entry(
            form,
            width=22,
            font=("Arial", 10)
        )

        self.duration_entry.grid(
            row=0,
            column=5,
            padx=8,
            pady=8
        )

        # =====================================================
        # FEES
        # =====================================================

        tk.Label(
            form,
            text="Fees",
            font=("Arial", 10, "bold"),
            bg="#F4F6F7"
        ).grid(
            row=1,
            column=0,
            padx=8,
            pady=8,
            sticky="w"
        )

        self.fees_entry = tk.Entry(
            form,
            width=22,
            font=("Arial", 10)
        )

        self.fees_entry.grid(
            row=1,
            column=1,
            padx=8,
            pady=8
        )

        # =====================================================
        # DESCRIPTION
        # =====================================================

        tk.Label(
            form,
            text="Description",
            font=("Arial", 10, "bold"),
            bg="#F4F6F7"
        ).grid(
            row=1,
            column=2,
            padx=8,
            pady=8,
            sticky="w"
        )

        self.description_entry = tk.Entry(
            form,
            width=22,
            font=("Arial", 10)
        )

        self.description_entry.grid(
            row=1,
            column=3,
            padx=8,
            pady=8
        )

        # =====================================================
        # BUTTON FRAME
        # =====================================================

        button_frame = tk.Frame(
            self.root,
            bg="#F4F6F7"
        )

        button_frame.pack(
            pady=5
        )

        # =====================================================
        # ADD BUTTON
        # =====================================================

        tk.Button(
            button_frame,
            text="Add Course",
            command=self.add_course,
            font=("Arial", 10, "bold"),
            bg="#27AE60",
            fg="white",
            width=14,
            padx=10,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        # =====================================================
        # UPDATE BUTTON
        # =====================================================

        tk.Button(
            button_frame,
            text="Update Course",
            command=self.update_course,
            font=("Arial", 10, "bold"),
            bg="#2980B9",
            fg="white",
            width=14,
            padx=10,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        # =====================================================
        # DELETE BUTTON
        # =====================================================

        tk.Button(
            button_frame,
            text="Delete Course",
            command=self.delete_course,
            font=("Arial", 10, "bold"),
            bg="#C0392B",
            fg="white",
            width=14,
            padx=10,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        # =====================================================
        # REFRESH BUTTON
        # =====================================================

        tk.Button(
            button_frame,
            text="Refresh",
            command=self.load_courses,
            font=("Arial", 10, "bold"),
            bg="#3498DB",
            fg="white",
            width=14,
            padx=10,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=3,
            padx=5
        )

        # =====================================================
        # CLEAR BUTTON
        # =====================================================

        tk.Button(
            button_frame,
            text="Clear",
            command=self.clear_fields,
            font=("Arial", 10, "bold"),
            bg="#7F8C8D",
            fg="white",
            width=14,
            padx=10,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=4,
            padx=5
        )

        # =====================================================
        # TABLE FRAME
        # =====================================================

        table_frame = tk.Frame(
            self.root,
            bg="white"
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        # =====================================================
        # TABLE COLUMNS
        # =====================================================

        columns = (
            "course_id",
            "course_name",
            "duration",
            "fees",
            "description"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        # =====================================================
        # HEADINGS
        # =====================================================

        headings = {
            "course_id": "Course ID",
            "course_name": "Course Name",
            "duration": "Duration",
            "fees": "Fees",
            "description": "Description"
        }

        for column in columns:

            self.tree.heading(
                column,
                text=headings[column]
            )

        # =====================================================
        # COLUMN WIDTH
        # =====================================================

        widths = {
            "course_id": 100,
            "course_name": 200,
            "duration": 150,
            "fees": 130,
            "description": 400
        }

        for column in columns:

            self.tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        # =====================================================
        # VERTICAL SCROLLBAR
        # =====================================================

        vertical_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        vertical_scrollbar.pack(
            side="right",
            fill="y"
        )

        # =====================================================
        # HORIZONTAL SCROLLBAR
        # =====================================================

        horizontal_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.tree.xview
        )

        horizontal_scrollbar.pack(
            side="bottom",
            fill="x"
        )

        self.tree.configure(
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        # =====================================================
        # SELECT ROW
        # =====================================================

        self.tree.bind(
            "<ButtonRelease-1>",
            self.select_course
        )

        # =====================================================
        # CLOSE WINDOW
        # =====================================================

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_window
        )

        # =====================================================
        # LOAD DATA
        # =====================================================

        self.load_courses()

    # =========================================================
    # CREATE / UPDATE DATABASE TABLE
    # =========================================================

    def create_courses_table(self):

        try:

            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS courses (
                    course_id INT PRIMARY KEY,
                    course_name VARCHAR(150) NOT NULL,
                    duration VARCHAR(100),
                    fees DECIMAL(10,2),
                    description TEXT
                )
            """)

            self.conn.commit()

            # =================================================
            # CHECK OLD TABLE
            # =================================================

            columns_to_add = {
                "duration": "VARCHAR(100)",
                "fees": "DECIMAL(10,2)",
                "description": "TEXT"
            }

            for column_name, column_type in columns_to_add.items():

                self.cursor.execute(
                    "SHOW COLUMNS FROM courses LIKE %s",
                    (column_name,)
                )

                result = self.cursor.fetchone()

                if not result:

                    self.cursor.execute(
                        f"""
                        ALTER TABLE courses
                        ADD COLUMN {column_name} {column_type}
                        """
                    )

            self.conn.commit()

        except Exception as e:

            messagebox.showerror(
                "Table Error",
                str(e)
            )

    # =========================================================
    # LOAD COURSES
    # =========================================================

    def load_courses(self):

        try:

            # Clear table

            for item in self.tree.get_children():

                self.tree.delete(item)

            self.cursor.execute("""
                SELECT
                    course_id,
                    course_name,
                    duration,
                    fees,
                    description
                FROM courses
                ORDER BY course_id
            """)

            rows = self.cursor.fetchall()

            for row in rows:

                self.tree.insert(
                    "",
                    "end",
                    values=row
                )

        except Exception as e:

            messagebox.showerror(
                "Course Error",
                str(e)
            )

    # =========================================================
    # ADD COURSE
    # =========================================================

    def add_course(self):

        course_id = self.course_id_entry.get().strip()
        course_name = self.course_name_entry.get().strip()
        duration = self.duration_entry.get().strip()
        fees = self.fees_entry.get().strip()
        description = self.description_entry.get().strip()

        # =====================================================
        # VALIDATION
        # =====================================================

        if course_id == "":

            messagebox.showwarning(
                "Validation",
                "Please enter Course ID."
            )

            return

        if course_name == "":

            messagebox.showwarning(
                "Validation",
                "Please enter Course Name."
            )

            return

        if duration == "":

            messagebox.showwarning(
                "Validation",
                "Please enter Course Duration."
            )

            return

        if fees == "":

            messagebox.showwarning(
                "Validation",
                "Please enter Course Fees."
            )

            return

        # =====================================================
        # COURSE ID VALIDATION
        # =====================================================

        try:

            course_id = int(course_id)

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Course ID must be a number."
            )

            return

        # =====================================================
        # FEES VALIDATION
        # =====================================================

        try:

            fees = float(fees)

            if fees < 0:

                messagebox.showwarning(
                    "Validation",
                    "Fees cannot be negative."
                )

                return

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Fees must be a valid number."
            )

            return

        # =====================================================
        # INSERT
        # =====================================================

        try:

            self.cursor.execute(
                """
                SELECT course_id
                FROM courses
                WHERE course_id=%s
                """,
                (course_id,)
            )

            existing = self.cursor.fetchone()

            if existing:

                messagebox.showwarning(
                    "Duplicate",
                    "Course ID already exists."
                )

                return

            self.cursor.execute(
                """
                INSERT INTO courses
                (
                    course_id,
                    course_name,
                    duration,
                    fees,
                    description
                )
                VALUES
                (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s
                )
                """,
                (
                    course_id,
                    course_name,
                    duration,
                    fees,
                    description
                )
            )

            self.conn.commit()

            messagebox.showinfo(
                "Success",
                "Course added successfully."
            )

            self.clear_fields()
            self.load_courses()

        except Exception as e:

            self.conn.rollback()

            messagebox.showerror(
                "Course Error",
                str(e)
            )

    # =========================================================
    # UPDATE COURSE
    # =========================================================

    def update_course(self):

        course_id = self.course_id_entry.get().strip()
        course_name = self.course_name_entry.get().strip()
        duration = self.duration_entry.get().strip()
        fees = self.fees_entry.get().strip()
        description = self.description_entry.get().strip()

        # =====================================================
        # VALIDATION
        # =====================================================

        if course_id == "":

            messagebox.showwarning(
                "Validation",
                "Please select a course first."
            )

            return

        if course_name == "":

            messagebox.showwarning(
                "Validation",
                "Please enter Course Name."
            )

            return

        if duration == "":

            messagebox.showwarning(
                "Validation",
                "Please enter Course Duration."
            )

            return

        if fees == "":

            messagebox.showwarning(
                "Validation",
                "Please enter Course Fees."
            )

            return

        # =====================================================
        # ID VALIDATION
        # =====================================================

        try:

            course_id = int(course_id)

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Course ID must be a number."
            )

            return

        # =====================================================
        # FEES VALIDATION
        # =====================================================

        try:

            fees = float(fees)

            if fees < 0:

                messagebox.showwarning(
                    "Validation",
                    "Fees cannot be negative."
                )

                return

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Fees must be a valid number."
            )

            return

        # =====================================================
        # UPDATE DATABASE
        # =====================================================

        try:

            self.cursor.execute(
                """
                UPDATE courses
                SET
                    course_name=%s,
                    duration=%s,
                    fees=%s,
                    description=%s
                WHERE course_id=%s
                """,
                (
                    course_name,
                    duration,
                    fees,
                    description,
                    course_id
                )
            )

            self.conn.commit()

            if self.cursor.rowcount == 0:

                messagebox.showwarning(
                    "Not Found",
                    "Course ID not found."
                )

            else:

                messagebox.showinfo(
                    "Success",
                    "Course updated successfully."
                )

            self.clear_fields()
            self.load_courses()

        except Exception as e:

            self.conn.rollback()

            messagebox.showerror(
                "Course Error",
                str(e)
            )

    # =========================================================
    # DELETE COURSE
    # =========================================================

    def delete_course(self):

        course_id = self.course_id_entry.get().strip()

        if course_id == "":

            messagebox.showwarning(
                "Validation",
                "Please select a course first."
            )

            return

        try:

            course_id = int(course_id)

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Course ID must be a number."
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this course?"
        )

        if not confirm:

            return

        try:

            self.cursor.execute(
                """
                DELETE FROM courses
                WHERE course_id=%s
                """,
                (course_id,)
            )

            self.conn.commit()

            if self.cursor.rowcount == 0:

                messagebox.showwarning(
                    "Not Found",
                    "Course ID not found."
                )

            else:

                messagebox.showinfo(
                    "Success",
                    "Course deleted successfully."
                )

            self.clear_fields()
            self.load_courses()

        except Exception as e:

            self.conn.rollback()

            messagebox.showerror(
                "Course Error",
                str(e)
            )

    # =========================================================
    # SELECT COURSE
    # =========================================================

    def select_course(self, event):

        selected = self.tree.focus()

        if not selected:

            return

        values = self.tree.item(
            selected,
            "values"
        )

        if not values:

            return

        # Course ID

        self.course_id_entry.delete(
            0,
            tk.END
        )

        self.course_id_entry.insert(
            0,
            values[0]
        )

        # Course Name

        self.course_name_entry.delete(
            0,
            tk.END
        )

        self.course_name_entry.insert(
            0,
            values[1]
        )

        # Duration

        self.duration_entry.delete(
            0,
            tk.END
        )

        self.duration_entry.insert(
            0,
            values[2]
        )

        # Fees

        self.fees_entry.delete(
            0,
            tk.END
        )

        self.fees_entry.insert(
            0,
            values[3]
        )

        # Description

        self.description_entry.delete(
            0,
            tk.END
        )

        self.description_entry.insert(
            0,
            values[4]
        )

    # =========================================================
    # CLEAR FIELDS
    # =========================================================

    def clear_fields(self):

        self.course_id_entry.delete(
            0,
            tk.END
        )

        self.course_name_entry.delete(
            0,
            tk.END
        )

        self.duration_entry.delete(
            0,
            tk.END
        )

        self.fees_entry.delete(
            0,
            tk.END
        )

        self.description_entry.delete(
            0,
            tk.END
        )

        try:

            self.tree.selection_remove(
                self.tree.selection()
            )

        except Exception:

            pass

    # =========================================================
    # CLOSE WINDOW
    # =========================================================

    def close_window(self):

        try:

            self.cursor.close()
            self.conn.close()

        except Exception:

            pass

        self.root.destroy()


# =============================================================
# DIRECT RUN
# =============================================================

if __name__ == "__main__":

    app = CourseSystem()

    app.root.mainloop()