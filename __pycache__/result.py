import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection


class ResultSystem:

    def __init__(self, parent):

        self.parent = parent

        # =====================================================
        # WINDOW
        # =====================================================

        self.window = tk.Toplevel(parent)
        self.window.title("Result Management System")
        self.window.geometry("1100x650")
        self.window.configure(bg="#ECF0F1")

        # =====================================================
        # DATABASE CONNECTION
        # =====================================================

        try:

            self.conn = get_connection()
            self.cursor = self.conn.cursor()

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

            self.window.destroy()
            return

        # =====================================================
        # CREATE RESULTS TABLE
        # =====================================================

        try:

            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS results (
                    result_id INT AUTO_INCREMENT PRIMARY KEY,
                    student_id INT,
                    semester VARCHAR(20),
                    subject VARCHAR(100),
                    marks DECIMAL(5,2),
                    grade VARCHAR(10)
                )
            """)

            self.conn.commit()

        except Exception as e:

            messagebox.showerror(
                "Table Error",
                str(e)
            )

        # =====================================================
        # TITLE
        # =====================================================

        title = tk.Label(
            self.window,
            text="RESULT MANAGEMENT SYSTEM",
            font=("Arial", 24, "bold"),
            bg="#2C3E50",
            fg="white",
            pady=15
        )

        title.pack(fill="x")

        # =====================================================
        # FORM
        # =====================================================

        form = tk.Frame(
            self.window,
            bg="#ECF0F1"
        )

        form.pack(
            pady=20
        )

        # =====================================================
        # RESULT ID
        # =====================================================

        tk.Label(
            form,
            text="Result ID",
            font=("Arial", 11, "bold"),
            bg="#ECF0F1"
        ).grid(
            row=0,
            column=0,
            padx=10,
            pady=10
        )

        self.result_id = tk.Entry(
            form,
            width=20,
           
        )

        self.result_id.grid(
            row=0,
            column=1,
            padx=10,
            pady=10
        )

        # =====================================================
        # STUDENT ID
        # =====================================================

        tk.Label(
            form,
            text="Student ID",
            font=("Arial", 11, "bold"),
            bg="#ECF0F1"
        ).grid(
            row=0,
            column=2,
            padx=10,
            pady=10
        )

        self.student_id = tk.Entry(
            form,
            width=20
        )

        self.student_id.grid(
            row=0,
            column=3,
            padx=10,
            pady=10
        )

        # =====================================================
        # SEMESTER
        # =====================================================

        tk.Label(
            form,
            text="Semester",
            font=("Arial", 11, "bold"),
            bg="#ECF0F1"
        ).grid(
            row=1,
            column=0,
            padx=10,
            pady=10
        )

        self.semester = ttk.Combobox(
            form,
            values=[
                "1",
                "2",
                "3",
                "4",
                "5",
                "6",
                "7",
                "8"
            ],
            width=18,
            
        )

        self.semester.grid(
            row=1,
            column=1,
            padx=10,
            pady=10
        )

        # =====================================================
        # SUBJECT
        # =====================================================

        tk.Label(
            form,
            text="Subject",
            font=("Arial", 11, "bold"),
            bg="#ECF0F1"
        ).grid(
            row=1,
            column=2,
            padx=10,
            pady=10
        )

        self.subject = tk.Entry(
            form,
            width=20
        )

        self.subject.grid(
            row=1,
            column=3,
            padx=10,
            pady=10
        )

        # =====================================================
        # MARKS
        # =====================================================

        tk.Label(
            form,
            text="Marks",
            font=("Arial", 11, "bold"),
            bg="#ECF0F1"
        ).grid(
            row=2,
            column=0,
            padx=10,
            pady=10
        )

        self.marks = tk.Entry(
            form,
            width=20
        )

        self.marks.grid(
            row=2,
            column=1,
            padx=10,
            pady=10
        )

        # =====================================================
        # GRADE
        # =====================================================

        tk.Label(
            form,
            text="Grade",
            font=("Arial", 11, "bold"),
            bg="#ECF0F1"
        ).grid(
            row=2,
            column=2,
            padx=10,
            pady=10
        )

        self.grade = ttk.Combobox(
            form,
            values=[
                "A+",
                "A",
                "B+",
                "B",
                "C+",
                "C",
                "D",
                "F"
            ],
            width=18,
          
        )

        self.grade.grid(
            row=2,
            column=3,
            padx=10,
            pady=10
        )

        # =====================================================
        # BUTTON FRAME
        # =====================================================

        button_frame = tk.Frame(
            self.window,
            bg="#ECF0F1"
        )

        button_frame.pack(
            pady=5
        )

        # =====================================================
        # ADD RESULT
        # =====================================================

        tk.Button(
            button_frame,
            text="Add Result",
            command=self.add_result,
            bg="#27AE60",
            fg="white",
            font=("Arial", 11, "bold"),
            width=14,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        # =====================================================
        # UPDATE RESULT
        # =====================================================

        tk.Button(
            button_frame,
            text="Update Result",
            command=self.update_result,
            bg="#2980B9",
            fg="white",
            font=("Arial", 11, "bold"),
            width=14,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        # =====================================================
        # DELETE RESULT
        # =====================================================

        tk.Button(
            button_frame,
            text="Delete Result",
            command=self.delete_result,
            bg="#E74C3C",
            fg="white",
            font=("Arial", 11, "bold"),
            width=14,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        # =====================================================
        # REFRESH
        # =====================================================

        tk.Button(
            button_frame,
            text="Refresh",
            command=self.load_results,
            bg="#34495E",
            fg="white",
            font=("Arial", 11, "bold"),
            width=14,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=3,
            padx=5
        )

        # =====================================================
        # CLEAR
        # =====================================================

        tk.Button(
            button_frame,
            text="Clear",
            command=self.clear_fields,
            bg="#7F8C8D",
            fg="white",
            font=("Arial", 11, "bold"),
            width=14,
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
            self.window,
            bg="white"
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        # =====================================================
        # TABLE
        # =====================================================

        columns = (
            "result_id",
            "student_id",
            "semester",
            "subject",
            "marks",
            "grade"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        # =====================================================
        # HEADINGS
        # =====================================================

        self.table.heading(
            "result_id",
            text="Result ID"
        )

        self.table.heading(
            "student_id",
            text="Student ID"
        )

        self.table.heading(
            "semester",
            text="Semester"
        )

        self.table.heading(
            "subject",
            text="Subject"
        )

        self.table.heading(
            "marks",
            text="Marks"
        )

        self.table.heading(
            "grade",
            text="Grade"
        )

        # =====================================================
        # COLUMN WIDTHS
        # =====================================================

        self.table.column(
            "result_id",
            width=100,
            anchor="center"
        )

        self.table.column(
            "student_id",
            width=120,
            anchor="center"
        )

        self.table.column(
            "semester",
            width=100,
            anchor="center"
        )

        self.table.column(
            "subject",
            width=200,
            anchor="center"
        )

        self.table.column(
            "marks",
            width=100,
            anchor="center"
        )

        self.table.column(
            "grade",
            width=100,
            anchor="center"
        )

        # =====================================================
        # SCROLLBAR
        # =====================================================

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        self.table.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        # =====================================================
        # SELECT ROW
        # =====================================================

        self.table.bind(
            "<ButtonRelease-1>",
            self.select_result
        )

        # =====================================================
        # LOAD DATA
        # =====================================================

        self.load_results()

    # =========================================================
    # ADD RESULT
    # =========================================================

    def add_result(self):

        student_id = self.student_id.get().strip()
        semester = self.semester.get().strip()
        subject = self.subject.get().strip()
        marks = self.marks.get().strip()
        grade = self.grade.get().strip()

        # -----------------------------------------------------
        # VALIDATION
        # -----------------------------------------------------

        if student_id == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Student ID."
            )
            return

        if semester == "":
            messagebox.showwarning(
                "Validation",
                "Please select Semester."
            )
            return

        if subject == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Subject."
            )
            return

        if marks == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Marks."
            )
            return

        if grade == "":
            messagebox.showwarning(
                "Validation",
                "Please select Grade."
            )
            return

        # -----------------------------------------------------
        # MARKS VALIDATION
        # -----------------------------------------------------

        try:

            marks_value = float(marks)

            if marks_value < 0 or marks_value > 100:

                messagebox.showwarning(
                    "Validation",
                    "Marks must be between 0 and 100."
                )
                return

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Marks must be a valid number."
            )
            return

        # -----------------------------------------------------
        # DATABASE
        # -----------------------------------------------------

        try:

            self.cursor.execute("""
                INSERT INTO results
                (
                    student_id,
                    semester,
                    subject,
                    marks,
                    grade
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                student_id,
                semester,
                subject,
                marks_value,
                grade
            ))

            self.conn.commit()

            # Get automatically generated Result ID
            new_result_id = self.cursor.lastrowid

            # Show Result ID in form
            self.result_id.config(
                state="normal"
            )

            self.result_id.delete(
                0,
                tk.END
            )

            self.result_id.insert(
                0,
                str(new_result_id)
            )

            self.result_id.config(
                
            )

            messagebox.showinfo(
                "Success",
                f"Result added successfully.\n\n"
                f"Result ID: {new_result_id}"
            )

            self.load_results()

        except Exception as e:

            self.conn.rollback()

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    # =========================================================
    # LOAD RESULTS
    # =========================================================

    def load_results(self):

        try:

            # Clear old table data

            for item in self.table.get_children():

                self.table.delete(item)

            self.cursor.execute("""
                SELECT
                    result_id,
                    student_id,
                    semester,
                    subject,
                    marks,
                    grade
                FROM results
                ORDER BY result_id DESC
            """)

            rows = self.cursor.fetchall()

            for row in rows:

                self.table.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        row[1],
                        row[2],
                        row[3],
                        row[4],
                        row[5]
                    )
                )

        except Exception as e:

            messagebox.showerror(
                "Load Error",
                str(e)
            )

    # =========================================================
    # SELECT RESULT
    # =========================================================

    def select_result(self, event):

        selected = self.table.focus()

        if not selected:
            return

        values = self.table.item(
            selected,
            "values"
        )

        if not values:
            return

        # -----------------------------------------------------
        # RESULT ID
        # -----------------------------------------------------

        self.result_id.config(
            state="normal"
        )

        self.result_id.delete(
            0,
            tk.END
        )

        self.result_id.insert(
            0,
            values[0]
        )

        self.result_id.config(
            state="readonly"
        )

        # -----------------------------------------------------
        # STUDENT ID
        # -----------------------------------------------------

        self.student_id.delete(
            0,
            tk.END
        )

        self.student_id.insert(
            0,
            values[1]
        )

        # -----------------------------------------------------
        # SEMESTER
        # -----------------------------------------------------

        self.semester.set(
            values[2]
        )

        # -----------------------------------------------------
        # SUBJECT
        # -----------------------------------------------------

        self.subject.delete(
            0,
            tk.END
        )

        self.subject.insert(
            0,
            values[3]
        )

        # -----------------------------------------------------
        # MARKS
        # -----------------------------------------------------

        self.marks.delete(
            0,
            tk.END
        )

        self.marks.insert(
            0,
            values[4]
        )

        # -----------------------------------------------------
        # GRADE
        # -----------------------------------------------------

        self.grade.set(
            values[5]
        )

    # =========================================================
    # UPDATE RESULT
    # =========================================================

    def update_result(self):

        result_id = self.result_id.get().strip()

        if result_id == "":

            messagebox.showwarning(
                "Selection",
                "Please select a result record first."
            )
            return

        student_id = self.student_id.get().strip()
        semester = self.semester.get().strip()
        subject = self.subject.get().strip()
        marks = self.marks.get().strip()
        grade = self.grade.get().strip()

        # -----------------------------------------------------
        # VALIDATION
        # -----------------------------------------------------

        if student_id == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Student ID."
            )
            return

        if semester == "":
            messagebox.showwarning(
                "Validation",
                "Please select Semester."
            )
            return

        if subject == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Subject."
            )
            return

        if marks == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Marks."
            )
            return

        if grade == "":
            messagebox.showwarning(
                "Validation",
                "Please select Grade."
            )
            return

        # -----------------------------------------------------
        # MARKS VALIDATION
        # -----------------------------------------------------

        try:

            marks_value = float(marks)

            if marks_value < 0 or marks_value > 100:

                messagebox.showwarning(
                    "Validation",
                    "Marks must be between 0 and 100."
                )
                return

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Marks must be a valid number."
            )
            return

        # -----------------------------------------------------
        # UPDATE DATABASE
        # -----------------------------------------------------

        try:

            self.cursor.execute("""
                UPDATE results
                SET
                    student_id=%s,
                    semester=%s,
                    subject=%s,
                    marks=%s,
                    grade=%s
                WHERE result_id=%s
            """, (
                student_id,
                semester,
                subject,
                marks_value,
                grade,
                result_id
            ))

            self.conn.commit()

            messagebox.showinfo(
                "Success",
                "Result updated successfully."
            )

            self.clear_fields()
            self.load_results()

        except Exception as e:

            self.conn.rollback()

            messagebox.showerror(
                "Update Error",
                str(e)
            )

    # =========================================================
    # DELETE RESULT
    # =========================================================

    def delete_result(self):

        result_id = self.result_id.get().strip()

        if result_id == "":

            messagebox.showwarning(
                "Selection",
                "Please select a result record first."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this result?"
        )

        if not confirm:
            return

        try:

            self.cursor.execute(
                "DELETE FROM results WHERE result_id=%s",
                (result_id,)
            )

            self.conn.commit()

            messagebox.showinfo(
                "Success",
                "Result deleted successfully."
            )

            self.clear_fields()
            self.load_results()

        except Exception as e:

            self.conn.rollback()

            messagebox.showerror(
                "Delete Error",
                str(e)
            )

    # =========================================================
    # CLEAR FIELDS
    # =========================================================

    def clear_fields(self):

        # Result ID
        self.result_id.config(
            state="normal"
        )

        self.result_id.delete(
            0,
            tk.END
        )

        self.result_id.config(
            state="readonly"
        )

        # Student ID
        self.student_id.delete(
            0,
            tk.END
        )

        # Semester
        self.semester.set("")

        # Subject
        self.subject.delete(
            0,
            tk.END
        )

        # Marks
        self.marks.delete(
            0,
            tk.END
        )

        # Grade
        self.grade.set("")

        # Clear table selection
        try:

            self.table.selection_remove(
                self.table.selection()
            )

        except:
            pass

    # =========================================================
    # CLOSE WINDOW
    # =========================================================

    def close_window(self):

        try:

            self.cursor.close()
            self.conn.close()

        except:
            pass

        self.window.destroy()


# =============================================================
# DIRECT RUN
# =============================================================

if __name__ == "__main__":

    root = tk.Tk()

    root.withdraw()

    app = ResultSystem(root)

    root.mainloop()