import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection


class FeesSystem:

    def __init__(self, parent=None):

        # =====================================================
        # CREATE WINDOW
        # =====================================================

        if parent is not None:
            self.root = tk.Toplevel(parent)
        else:
            self.root = tk.Tk()

        self.root.title("Fee Management System")
        self.root.geometry("1250x720")
        self.root.configure(bg="#F4F6F7")
        self.root.minsize(1100, 650)

        # =====================================================
        # CREATE / UPDATE TABLE
        # =====================================================

        self.create_fees_table()

        # =====================================================
        # HEADER
        # =====================================================

        header = tk.Frame(
            self.root,
            bg="#173B57",
            height=80
        )

        header.pack(fill="x")

        tk.Label(
            header,
            text="FEE MANAGEMENT SYSTEM",
            font=("Arial", 22, "bold"),
            bg="#173B57",
            fg="white"
        ).pack(pady=22)

        # =====================================================
        # FORM
        # =====================================================

        form = tk.LabelFrame(
            self.root,
            text="Fee Information",
            font=("Arial", 12, "bold"),
            bg="#F4F6F7",
            padx=15,
            pady=10
        )

        form.pack(
            fill="x",
            padx=30,
            pady=20
        )

        # =====================================================
        # STUDENT ID
        # =====================================================

        tk.Label(
            form,
            text="Student ID",
            font=("Arial", 10, "bold"),
            bg="#F4F6F7"
        ).grid(
            row=0,
            column=0,
            padx=8,
            pady=8,
            sticky="w"
        )

        self.student_id_entry = tk.Entry(
            form,
            width=20,
            font=("Arial", 10)
        )

        self.student_id_entry.grid(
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
            width=20,
            font=("Arial", 10)
        )

        self.course_name_entry.grid(
            row=0,
            column=3,
            padx=8,
            pady=8
        )

        # =====================================================
        # TOTAL FEE
        # =====================================================

        tk.Label(
            form,
            text="Total Fee",
            font=("Arial", 10, "bold"),
            bg="#F4F6F7"
        ).grid(
            row=0,
            column=4,
            padx=8,
            pady=8,
            sticky="w"
        )

        self.total_fee_entry = tk.Entry(
            form,
            width=20,
            font=("Arial", 10)
        )

        self.total_fee_entry.grid(
            row=0,
            column=5,
            padx=8,
            pady=8
        )

        # =====================================================
        # PAID FEE
        # =====================================================

        tk.Label(
            form,
            text="Paid Fee",
            font=("Arial", 10, "bold"),
            bg="#F4F6F7"
        ).grid(
            row=1,
            column=0,
            padx=8,
            pady=8,
            sticky="w"
        )

        self.paid_fee_entry = tk.Entry(
            form,
            width=20,
            font=("Arial", 10)
        )

        self.paid_fee_entry.grid(
            row=1,
            column=1,
            padx=8,
            pady=8
        )

        # =====================================================
        # DUE FEE
        # =====================================================

        tk.Label(
            form,
            text="Due Fee",
            font=("Arial", 10, "bold"),
            bg="#F4F6F7"
        ).grid(
            row=1,
            column=2,
            padx=8,
            pady=8,
            sticky="w"
        )

        self.due_fee_entry = tk.Entry(
            form,
            width=20,
            font=("Arial", 10),
            state="readonly"
        )

        self.due_fee_entry.grid(
            row=1,
            column=3,
            padx=8,
            pady=8
        )

        # =====================================================
        # PAYMENT DATE
        # =====================================================

        tk.Label(
            form,
            text="Payment Date",
            font=("Arial", 10, "bold"),
            bg="#F4F6F7"
        ).grid(
            row=1,
            column=4,
            padx=8,
            pady=8,
            sticky="w"
        )

        self.payment_date_entry = tk.Entry(
            form,
            width=20,
            font=("Arial", 10)
        )

        self.payment_date_entry.grid(
            row=1,
            column=5,
            padx=8,
            pady=8
        )

        # =====================================================
        # PAYMENT MODE
        # =====================================================

        tk.Label(
            form,
            text="Payment Mode",
            font=("Arial", 10, "bold"),
            bg="#F4F6F7"
        ).grid(
            row=2,
            column=0,
            padx=8,
            pady=8,
            sticky="w"
        )

        self.payment_mode_entry = ttk.Combobox(
            form,
            values=[
                "Cash",
                "UPI",
                "Card",
                "Bank Transfer",
                "Cheque"
            ],
            state="readonly",
            width=18
        )

        self.payment_mode_entry.grid(
            row=2,
            column=1,
            padx=8,
            pady=8
        )

        # =====================================================
        # STATUS
        # =====================================================

        tk.Label(
            form,
            text="Status",
            font=("Arial", 10, "bold"),
            bg="#F4F6F7"
        ).grid(
            row=2,
            column=2,
            padx=8,
            pady=8,
            sticky="w"
        )

        self.status_entry = ttk.Combobox(
            form,
            values=[
                "Paid",
                "Pending",
                "Partial"
            ],
            state="readonly",
            width=18
        )

        self.status_entry.grid(
            row=2,
            column=3,
            padx=8,
            pady=8
        )

        # =====================================================
        # CALCULATE DUE FEE BUTTON
        # =====================================================

        tk.Button(
            form,
            text="Calculate Due",
            command=self.calculate_due_fee,
            font=("Arial", 10, "bold"),
            bg="#8E44AD",
            fg="white",
            width=18,
            pady=5,
            cursor="hand2"
        ).grid(
            row=2,
            column=4,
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

        button_frame.pack(pady=5)

        # ADD
        tk.Button(
            button_frame,
            text="Add Fee",
            command=self.add_fee,
            font=("Arial", 10, "bold"),
            bg="#27AE60",
            fg="white",
            width=13,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=0,
            padx=5
        )

        # UPDATE
        tk.Button(
            button_frame,
            text="Update Fee",
            command=self.update_fee,
            font=("Arial", 10, "bold"),
            bg="#2980B9",
            fg="white",
            width=13,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        # DELETE
        tk.Button(
            button_frame,
            text="Delete Fee",
            command=self.delete_fee,
            font=("Arial", 10, "bold"),
            bg="#C0392B",
            fg="white",
            width=13,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=2,
            padx=5
        )

        # REFRESH
        tk.Button(
            button_frame,
            text="Refresh",
            command=self.load_fees,
            font=("Arial", 10, "bold"),
            bg="#3498DB",
            fg="white",
            width=13,
            pady=7,
            cursor="hand2"
        ).grid(
            row=0,
            column=3,
            padx=5
        )

        # CLEAR
        tk.Button(
            button_frame,
            text="Clear",
            command=self.clear_fields,
            font=("Arial", 10, "bold"),
            bg="#7F8C8D",
            fg="white",
            width=13,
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
            padx=30,
            pady=15
        )

        # =====================================================
        # VERTICAL SCROLLBAR
        # =====================================================

        vertical_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical"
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
            orient="horizontal"
        )

        horizontal_scrollbar.pack(
            side="bottom",
            fill="x"
        )

        # =====================================================
        # TABLE
        # =====================================================

        self.tree = ttk.Treeview(
            table_frame,
            columns=(
                "Student ID",
                "Course Name",
                "Total Fee",
                "Paid Fee",
                "Due Fee",
                "Payment Date",
                "Payment Mode",
                "Status"
            ),
            show="headings",
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        vertical_scrollbar.config(
            command=self.tree.yview
        )

        horizontal_scrollbar.config(
            command=self.tree.xview
        )

        # =====================================================
        # HEADINGS
        # =====================================================

        headings = [
            "Student ID",
            "Course Name",
            "Total Fee",
            "Paid Fee",
            "Due Fee",
            "Payment Date",
            "Payment Mode",
            "Status"
        ]

        for heading in headings:

            self.tree.heading(
                heading,
                text=heading
            )

        # =====================================================
        # COLUMN WIDTHS
        # =====================================================

        widths = {
            "Student ID": 120,
            "Course Name": 180,
            "Total Fee": 130,
            "Paid Fee": 130,
            "Due Fee": 130,
            "Payment Date": 150,
            "Payment Mode": 160,
            "Status": 130
        }

        for column in headings:

            self.tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        self.tree.pack(
            fill="both",
            expand=True
        )

        # =====================================================
        # ROW SELECT
        # =====================================================

        self.tree.bind(
            "<ButtonRelease-1>",
            self.select_fee
        )

        # =====================================================
        # AUTO CALCULATE DUE WHEN PAID/TOTAL CHANGES
        # =====================================================

        self.total_fee_entry.bind(
            "<KeyRelease>",
            self.auto_calculate_due
        )

        self.paid_fee_entry.bind(
            "<KeyRelease>",
            self.auto_calculate_due
        )

        # =====================================================
        # LOAD DATA
        # =====================================================

        self.load_fees()

    # =========================================================
    # CREATE / UPDATE FEES TABLE
    # =========================================================

    def create_fees_table(self):

        conn = None
        cursor = None

        try:

            conn = get_connection()

            if conn is None:
                raise Exception(
                    "Database connection failed."
                )

            cursor = conn.cursor()

            # -------------------------------------------------
            # CREATE TABLE IF NOT EXISTS
            # -------------------------------------------------

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS fees (
                    fee_id INT AUTO_INCREMENT PRIMARY KEY,
                    student_id VARCHAR(50) NOT NULL,
                    course_name VARCHAR(100) NOT NULL,
                    total_fee DECIMAL(10,2) NOT NULL,
                    paid_fee DECIMAL(10,2) NOT NULL,
                    due_fee DECIMAL(10,2) NOT NULL,
                    payment_date DATE,
                    payment_mode VARCHAR(50),
                    status VARCHAR(30)
                )
            """)

            conn.commit()

            # -------------------------------------------------
            # ADD MISSING COLUMNS TO OLD TABLE
            # -------------------------------------------------

            columns_to_add = {
                "course_name": "VARCHAR(100)",
                "total_fee": "DECIMAL(10,2)",
                "paid_fee": "DECIMAL(10,2)",
                "due_fee": "DECIMAL(10,2)",
                "payment_date": "DATE",
                "payment_mode": "VARCHAR(50)",
                "status": "VARCHAR(30)"
            }

            for column_name, column_type in columns_to_add.items():

                cursor.execute(
                    "SHOW COLUMNS FROM fees LIKE %s",
                    (column_name,)
                )

                result = cursor.fetchone()

                if not result:

                    cursor.execute(
                        f"""
                        ALTER TABLE fees
                        ADD COLUMN {column_name} {column_type}
                        """
                    )

            conn.commit()

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

        finally:

            if cursor:
                cursor.close()

            if conn:
                conn.close()

    # =========================================================
    # CALCULATE DUE FEE
    # =========================================================

    def calculate_due_fee(self):

        total = self.total_fee_entry.get().strip()
        paid = self.paid_fee_entry.get().strip()

        if total == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Total Fee."
            )
            return

        if paid == "":
            paid = "0"

        try:

            total = float(total)
            paid = float(paid)

            if total < 0:
                messagebox.showwarning(
                    "Validation",
                    "Total Fee cannot be negative."
                )
                return

            if paid < 0:
                messagebox.showwarning(
                    "Validation",
                    "Paid Fee cannot be negative."
                )
                return

            if paid > total:

                messagebox.showwarning(
                    "Validation",
                    "Paid Fee cannot be greater than Total Fee."
                )

                return

            due = total - paid

            self.due_fee_entry.config(
                state="normal"
            )

            self.due_fee_entry.delete(
                0,
                tk.END
            )

            self.due_fee_entry.insert(
                0,
                f"{due:.2f}"
            )

            self.due_fee_entry.config(
                state="readonly"
            )

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Total Fee and Paid Fee must be valid numbers."
            )

    # =========================================================
    # AUTO CALCULATE DUE
    # =========================================================

    def auto_calculate_due(self, event=None):

        total = self.total_fee_entry.get().strip()
        paid = self.paid_fee_entry.get().strip()

        if total == "":
            return

        if paid == "":
            paid = "0"

        try:

            total = float(total)
            paid = float(paid)

            if total >= 0 and paid >= 0:

                due = total - paid

                if due >= 0:

                    self.due_fee_entry.config(
                        state="normal"
                    )

                    self.due_fee_entry.delete(
                        0,
                        tk.END
                    )

                    self.due_fee_entry.insert(
                        0,
                        f"{due:.2f}"
                    )

                    self.due_fee_entry.config(
                        state="readonly"
                    )

        except ValueError:
            pass

    # =========================================================
    # LOAD FEES
    # =========================================================

    def load_fees(self):

        conn = None
        cursor = None

        try:

            for item in self.tree.get_children():

                self.tree.delete(item)

            conn = get_connection()

            if conn is None:
                return

            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    fee_id,
                    student_id,
                    course_name,
                    total_fee,
                    paid_fee,
                    due_fee,
                    payment_date,
                    payment_mode,
                    status
                FROM fees
                ORDER BY fee_id DESC
            """)

            rows = cursor.fetchall()

            for row in rows:

                fee_id = str(row[0])

                self.tree.insert(
                    "",
                    "end",
                    iid=fee_id,
                    values=(
                        row[1],
                        row[2],
                        row[3],
                        row[4],
                        row[5],
                        row[6],
                        row[7],
                        row[8]
                    )
                )

        except Exception as e:

            messagebox.showerror(
                "Fee Error",
                str(e)
            )

        finally:

            if cursor:
                cursor.close()

            if conn:
                conn.close()

    # =========================================================
    # ADD FEE
    # =========================================================

    def add_fee(self):

        student_id = self.student_id_entry.get().strip()
        course_name = self.course_name_entry.get().strip()
        total_fee = self.total_fee_entry.get().strip()
        paid_fee = self.paid_fee_entry.get().strip()
        payment_date = self.payment_date_entry.get().strip()
        payment_mode = self.payment_mode_entry.get().strip()
        status = self.status_entry.get().strip()

        # -----------------------------------------------------
        # VALIDATION
        # -----------------------------------------------------

        if student_id == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Student ID."
            )
            return

        if course_name == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Course Name."
            )
            return

        if total_fee == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Total Fee."
            )
            return

        if paid_fee == "":
            paid_fee = "0"

        if payment_date == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Payment Date."
            )
            return

        if payment_mode == "":
            messagebox.showwarning(
                "Validation",
                "Please select Payment Mode."
            )
            return

        if status == "":
            messagebox.showwarning(
                "Validation",
                "Please select Status."
            )
            return

        # -----------------------------------------------------
        # FEE CALCULATION
        # -----------------------------------------------------

        try:

            total_fee = float(total_fee)
            paid_fee = float(paid_fee)

            if total_fee < 0:

                messagebox.showwarning(
                    "Validation",
                    "Total Fee cannot be negative."
                )
                return

            if paid_fee < 0:

                messagebox.showwarning(
                    "Validation",
                    "Paid Fee cannot be negative."
                )
                return

            if paid_fee > total_fee:

                messagebox.showwarning(
                    "Validation",
                    "Paid Fee cannot be greater than Total Fee."
                )
                return

            due_fee = total_fee - paid_fee

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Total Fee and Paid Fee must be valid numbers."
            )
            return

        # -----------------------------------------------------
        # DATABASE INSERT
        # -----------------------------------------------------

        conn = None
        cursor = None

        try:

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO fees
                (
                    student_id,
                    course_name,
                    total_fee,
                    paid_fee,
                    due_fee,
                    payment_date,
                    payment_mode,
                    status
                )
                VALUES
                (
                    %s, %s, %s, %s,
                    %s, %s, %s, %s
                )
            """, (
                student_id,
                course_name,
                total_fee,
                paid_fee,
                due_fee,
                payment_date,
                payment_mode,
                status
            ))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Fee record added successfully."
            )

            self.clear_fields()
            self.load_fees()

        except Exception as e:

            if conn:
                conn.rollback()

            messagebox.showerror(
                "Fee Error",
                str(e)
            )

        finally:

            if cursor:
                cursor.close()

            if conn:
                conn.close()

    # =========================================================
    # UPDATE FEE
    # =========================================================

    def update_fee(self):

        selected = self.tree.focus()

        if not selected:

            messagebox.showwarning(
                "Selection",
                "Please select a fee record from the table first."
            )

            return

        fee_id = selected

        student_id = self.student_id_entry.get().strip()
        course_name = self.course_name_entry.get().strip()
        total_fee = self.total_fee_entry.get().strip()
        paid_fee = self.paid_fee_entry.get().strip()
        payment_date = self.payment_date_entry.get().strip()
        payment_mode = self.payment_mode_entry.get().strip()
        status = self.status_entry.get().strip()

        # -----------------------------------------------------
        # VALIDATION
        # -----------------------------------------------------

        if student_id == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Student ID."
            )
            return

        if course_name == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Course Name."
            )
            return

        if total_fee == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Total Fee."
            )
            return

        if paid_fee == "":
            paid_fee = "0"

        if payment_date == "":
            messagebox.showwarning(
                "Validation",
                "Please enter Payment Date."
            )
            return

        if payment_mode == "":
            messagebox.showwarning(
                "Validation",
                "Please select Payment Mode."
            )
            return

        if status == "":
            messagebox.showwarning(
                "Validation",
                "Please select Status."
            )
            return

        # -----------------------------------------------------
        # CALCULATION
        # -----------------------------------------------------

        try:

            total_fee = float(total_fee)
            paid_fee = float(paid_fee)

            if total_fee < 0:

                messagebox.showwarning(
                    "Validation",
                    "Total Fee cannot be negative."
                )
                return

            if paid_fee < 0:

                messagebox.showwarning(
                    "Validation",
                    "Paid Fee cannot be negative."
                )
                return

            if paid_fee > total_fee:

                messagebox.showwarning(
                    "Validation",
                    "Paid Fee cannot be greater than Total Fee."
                )
                return

            due_fee = total_fee - paid_fee

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Total Fee and Paid Fee must be valid numbers."
            )
            return

        # -----------------------------------------------------
        # UPDATE DATABASE
        # -----------------------------------------------------

        conn = None
        cursor = None

        try:

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE fees
                SET
                    student_id=%s,
                    course_name=%s,
                    total_fee=%s,
                    paid_fee=%s,
                    due_fee=%s,
                    payment_date=%s,
                    payment_mode=%s,
                    status=%s
                WHERE fee_id=%s
            """, (
                student_id,
                course_name,
                total_fee,
                paid_fee,
                due_fee,
                payment_date,
                payment_mode,
                status,
                fee_id
            ))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Fee record updated successfully."
            )

            self.clear_fields()
            self.load_fees()

        except Exception as e:

            if conn:
                conn.rollback()

            messagebox.showerror(
                "Fee Error",
                str(e)
            )

        finally:

            if cursor:
                cursor.close()

            if conn:
                conn.close()

    # =========================================================
    # DELETE FEE
    # =========================================================

    def delete_fee(self):

        selected = self.tree.focus()

        if not selected:

            messagebox.showwarning(
                "Selection",
                "Please select a fee record from the table first."
            )

            return

        fee_id = selected

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this fee record?"
        )

        if not confirm:
            return

        conn = None
        cursor = None

        try:

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM fees WHERE fee_id=%s",
                (fee_id,)
            )

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Fee record deleted successfully."
            )

            self.clear_fields()
            self.load_fees()

        except Exception as e:

            if conn:
                conn.rollback()

            messagebox.showerror(
                "Fee Error",
                str(e)
            )

        finally:

            if cursor:
                cursor.close()

            if conn:
                conn.close()

    # =========================================================
    # SELECT FEE
    # =========================================================

    def select_fee(self, event):

        selected = self.tree.focus()

        if not selected:
            return

        values = self.tree.item(
            selected,
            "values"
        )

        if not values:
            return

        # Student ID
        self.student_id_entry.delete(
            0,
            tk.END
        )

        self.student_id_entry.insert(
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

        # Total Fee
        self.total_fee_entry.delete(
            0,
            tk.END
        )

        self.total_fee_entry.insert(
            0,
            values[2]
        )

        # Paid Fee
        self.paid_fee_entry.delete(
            0,
            tk.END
        )

        self.paid_fee_entry.insert(
            0,
            values[3]
        )

        # Due Fee
        self.due_fee_entry.config(
            state="normal"
        )

        self.due_fee_entry.delete(
            0,
            tk.END
        )

        self.due_fee_entry.insert(
            0,
            values[4]
        )

        self.due_fee_entry.config(
            state="readonly"
        )

        # Payment Date
        self.payment_date_entry.delete(
            0,
            tk.END
        )

        self.payment_date_entry.insert(
            0,
            values[5]
        )

        # Payment Mode
        self.payment_mode_entry.set(
            values[6]
        )

        # Status
        self.status_entry.set(
            values[7]
        )

    # =========================================================
    # CLEAR FIELDS
    # =========================================================

    def clear_fields(self):

        self.student_id_entry.delete(
            0,
            tk.END
        )

        self.course_name_entry.delete(
            0,
            tk.END
        )

        self.total_fee_entry.delete(
            0,
            tk.END
        )

        self.paid_fee_entry.delete(
            0,
            tk.END
        )

        self.due_fee_entry.config(
            state="normal"
        )

        self.due_fee_entry.delete(
            0,
            tk.END
        )

        self.due_fee_entry.config(
            state="readonly"
        )

        self.payment_date_entry.delete(
            0,
            tk.END
        )

        self.payment_mode_entry.set("")

        self.status_entry.set("")

        try:

            self.tree.selection_remove(
                self.tree.selection()
            )

        except:
            pass


# =============================================================
# RUN DIRECTLY
# =============================================================

if __name__ == "__main__":

    app = FeesSystem()

    app.root.mainloop()