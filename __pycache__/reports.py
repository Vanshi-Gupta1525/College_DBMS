import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection


class ReportsSystem:

    def __init__(self, parent):

        self.window = tk.Toplevel(parent)

        self.window.title("College Reports")

        self.window.geometry("1250x720")

        self.window.minsize(900, 600)

        self.window.configure(
            bg="#F3F4F6"
        )

        self.create_interface()

    # =========================================================
    # INTERFACE
    # =========================================================

    def create_interface(self):

        # -----------------------------------------------------
        # TITLE
        # -----------------------------------------------------

        title = tk.Label(
            self.window,
            text="COLLEGE REPORTS",
            font=("Arial", 22, "bold"),
            bg="#F3F4F6",
            fg="#1E3A8A"
        )

        title.pack(pady=20)

        # -----------------------------------------------------
        # BUTTON FRAME
        # -----------------------------------------------------

        button_frame = tk.Frame(
            self.window,
            bg="#F3F4F6"
        )

        button_frame.pack(pady=10)

        buttons = [
            ("Student Report", self.student_report),
            ("Teacher Report", self.teacher_report),
            ("Course Report", self.course_report),
            ("Fee Report", self.fee_report),
            ("Result Report", self.result_report)
        ]

        for text, command in buttons:

            tk.Button(
                button_frame,
                text=text,
                width=18,
                font=("Arial", 10, "bold"),
                bg="#2563EB",
                fg="white",
                activebackground="#1D4ED8",
                activeforeground="white",
                command=command,
                cursor="hand2",
                relief="flat",
                padx=5,
                pady=5
            ).pack(
                side="left",
                padx=5
            )

        # -----------------------------------------------------
        # TABLE FRAME
        # -----------------------------------------------------

        self.table_frame = tk.Frame(
            self.window,
            bg="white",
            bd=1,
            relief="solid"
        )

        self.table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

    # =========================================================
    # CLEAR TABLE
    # =========================================================

    def clear_table(self):

        for widget in self.table_frame.winfo_children():

            widget.destroy()

    # =========================================================
    # DISPLAY DATA
    # =========================================================

    def display_data(
        self,
        columns,
        headings,
        rows,
        widths=None
    ):

        self.clear_table()

        # -----------------------------------------------------
        # TABLE CONTAINER
        # -----------------------------------------------------

        table_container = tk.Frame(
            self.table_frame,
            bg="white"
        )

        table_container.pack(
            fill="both",
            expand=True
        )

        # =====================================================
        # IMPORTANT
        # =====================================================
        # width Treeview constructor mein NAHI dena hai.
        # Width neeche table.column() mein set hogi.
        # =====================================================

        table = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            selectmode="browse"
        )

        # -----------------------------------------------------
        # VERTICAL SCROLLBAR
        # -----------------------------------------------------

        scrollbar_y = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=table.yview
        )

        # -----------------------------------------------------
        # HORIZONTAL SCROLLBAR
        # -----------------------------------------------------

        scrollbar_x = ttk.Scrollbar(
            table_container,
            orient="horizontal",
            command=table.xview
        )

        # -----------------------------------------------------
        # CONNECT SCROLLBARS
        # -----------------------------------------------------

        table.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        # -----------------------------------------------------
        # HEADINGS + COLUMN WIDTH
        # -----------------------------------------------------

        for i, column in enumerate(columns):

            heading = headings[i]

            table.heading(
                column,
                text=heading
            )

            # Width yahan set karna hai
            if widths and i < len(widths):

                column_width = widths[i]

            else:

                column_width = 150

            table.column(
                column,
                width=column_width,
                minwidth=80,
                anchor="center",
                stretch=False
            )

        # -----------------------------------------------------
        # INSERT DATA
        # -----------------------------------------------------

        for row in rows:

            clean_row = []

            for value in row:

                if value is None:

                    clean_row.append("-")

                else:

                    clean_row.append(str(value))

            table.insert(
                "",
                "end",
                values=clean_row
            )

        # -----------------------------------------------------
        # TABLE PACK
        # -----------------------------------------------------

        table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        # -----------------------------------------------------
        # VERTICAL SCROLLBAR
        # -----------------------------------------------------

        scrollbar_y.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        # -----------------------------------------------------
        # HORIZONTAL SCROLLBAR
        # -----------------------------------------------------

        scrollbar_x.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        # -----------------------------------------------------
        # GRID CONFIGURATION
        # -----------------------------------------------------

        table_container.grid_rowconfigure(
            0,
            weight=1
        )

        table_container.grid_columnconfigure(
            0,
            weight=1
        )

        # Store table
        self.table = table

    # =========================================================
    # GET ACTUAL TABLE COLUMNS
    # =========================================================

    def get_table_columns(
        self,
        cursor,
        table_name
    ):

        cursor.execute(
            f"DESCRIBE `{table_name}`"
        )

        result = cursor.fetchall()

        columns = []

        for row in result:

            columns.append(
                row[0]
            )

        return columns

    # =========================================================
    # MAKE HEADING
    # =========================================================

    def make_heading(
        self,
        column
    ):

        heading_map = {

            "student_id": "Student ID",
            "studentid": "Student ID",

            "teacher_id": "Teacher ID",
            "teacherid": "Teacher ID",

            "course_id": "Course ID",
            "courseid": "Course ID",

            "fee_id": "Fee ID",
            "feeid": "Fee ID",

            "result_id": "Result ID",
            "resultid": "Result ID",

            "name": "Name",

            "father_name": "Father Name",
            "father": "Father Name",

            "age": "Age",

            "gender": "Gender",

            "course": "Course",
            "course_name": "Course Name",

            "semester": "Semester",

            "mobile": "Mobile",

            "contact": "Contact",

            "email": "Email",

            "address": "Address",

            "department": "Department",

            "subject": "Subject",

            "marks": "Marks",

            "grade": "Grade",

            "duration": "Duration",

            "fees": "Fees",

            "description": "Description",

            "amount": "Amount",

            "total_fee": "Total Fee",

            "paid_fee": "Paid Fee",

            "due_fee": "Due Fee",

            "payment_date": "Payment Date",

            "payment_mode": "Payment Mode",

            "mode": "Payment Mode",

            "status": "Status"
        }

        if column in heading_map:

            return heading_map[column]

        return column.replace(
            "_",
            " "
        ).title()

    # =========================================================
    # GENERATE REPORT
    # =========================================================

    def generate_report(
        self,
        table_name
    ):

        connection = None

        cursor = None

        try:

            connection = get_connection()

            if connection is None:

                messagebox.showerror(
                    "Database Error",
                    "Database connection failed."
                )

                return

            cursor = connection.cursor()

            # -------------------------------------------------
            # GET ACTUAL COLUMNS
            # -------------------------------------------------

            actual_columns = self.get_table_columns(
                cursor,
                table_name
            )

            if not actual_columns:

                messagebox.showwarning(
                    "Report",
                    f"{table_name} table mein koi column nahi mila."
                )

                return

            # -------------------------------------------------
            # SELECT COLUMNS
            # -------------------------------------------------

            column_sql = ", ".join(
                f"`{column}`"
                for column in actual_columns
            )

            cursor.execute(
                f"""
                SELECT {column_sql}
                FROM `{table_name}`
                """
            )

            rows = cursor.fetchall()

            # -------------------------------------------------
            # CREATE HEADINGS
            # -------------------------------------------------

            headings = []

            for column in actual_columns:

                headings.append(
                    self.make_heading(column)
                )

            # -------------------------------------------------
            # AUTOMATIC COLUMN WIDTH
            # -------------------------------------------------

            widths = []

            for column, heading in zip(
                actual_columns,
                headings
            ):

                # Long text fields
                if column in (
                    "description",
                    "address",
                    "email"
                ):

                    widths.append(220)

                # Names
                elif column in (
                    "name",
                    "father_name",
                    "course_name",
                    "qualification"
                ):

                    widths.append(160)

                # Mobile/contact
                elif column in (
                    "mobile",
                    "contact"
                ):

                    widths.append(140)

                # IDs
                elif column in (
                    "student_id",
                    "teacher_id",
                    "course_id",
                    "fee_id",
                    "result_id"
                ):

                    widths.append(110)

                # Gender
                elif column == "gender":

                    widths.append(100)

                # Age
                elif column == "age":

                    widths.append(80)

                # Marks / grade
                elif column in (
                    "marks",
                    "grade"
                ):

                    widths.append(100)

                # Fees
                elif column in (
                    "fees",
                    "amount",
                    "total_fee",
                    "paid_fee",
                    "due_fee"
                ):

                    widths.append(120)

                # Duration
                elif column == "duration":

                    widths.append(120)

                # Default
                else:

                    if len(heading) <= 10:

                        widths.append(120)

                    elif len(heading) <= 15:

                        widths.append(140)

                    else:

                        widths.append(170)

            # -------------------------------------------------
            # DISPLAY
            # -------------------------------------------------

            self.display_data(
                actual_columns,
                headings,
                rows,
                widths
            )

        except Exception as e:

            messagebox.showerror(
                "Report Error",
                str(e)
            )

        finally:

            if cursor:

                cursor.close()

            if connection:

                connection.close()

    # =========================================================
    # STUDENT REPORT
    # =========================================================

    def student_report(self):

        self.generate_report(
            "students"
        )

    # =========================================================
    # TEACHER REPORT
    # =========================================================

    def teacher_report(self):

        self.generate_report(
            "teachers"
        )

    # =========================================================
    # COURSE REPORT
    # =========================================================

    def course_report(self):

        self.generate_report(
            "courses"
        )

    # =========================================================
    # FEE REPORT
    # =========================================================

    def fee_report(self):

        self.generate_report(
            "fees"
        )

    # =========================================================
    # RESULT REPORT
    # =========================================================

    def result_report(self):

        self.generate_report(
            "results"
        )


# =============================================================
# DIRECT RUN
# =============================================================

if __name__ == "__main__":

    root = tk.Tk()

    root.withdraw()

    app = ReportsSystem(root)

    root.mainloop()