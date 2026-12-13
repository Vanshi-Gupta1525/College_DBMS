import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection


class  AttendanceSystem:

    def __init__(self, parent):

        self.window = tk.Toplevel(parent)
        self.window.title("Attendance Management")
        self.window.geometry("900x600")
        self.window.configure(bg="#f3f4f6")

        self.create_form()
        self.create_table()
        self.load_attendance()

    # ---------------- FORM ----------------

    def create_form(self):

        form = tk.LabelFrame(
            self.window,
            text="Attendance Information",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=15,
            pady=15
        )

        form.pack(
            fill="x",
            padx=20,
            pady=20
        )

        labels = [
            "Attendance ID",
            "Student ID",
            "Date",
            "Status"
        ]

        self.entries = {}

        for index, label in enumerate(labels):

            tk.Label(
                form,
                text=label,
                bg="white",
                font=("Arial", 10, "bold")
            ).grid(
                row=0,
                column=index,
                padx=10,
                pady=5
            )

            if label == "Status":

                entry = ttk.Combobox(
                    form,
                    values=[
                        "Present",
                        "Absent"
                    ],
                    width=20
                )

            else:

                entry = tk.Entry(
                    form,
                    width=22
                )

            entry.grid(
                row=1,
                column=index,
                padx=10,
                pady=5
            )

            self.entries[label] = entry

        button_frame = tk.Frame(
            self.window,
            bg="#f3f4f6"
        )

        button_frame.pack(
            fill="x",
            padx=20
        )

        buttons = [
            ("Add", self.add_attendance),
            ("Update", self.update_attendance),
            ("Delete", self.delete_attendance),
            ("Clear", self.clear_fields)
        ]

        for text, command in buttons:

            tk.Button(
                button_frame,
                text=text,
                width=15,
                font=("Arial", 10, "bold"),
                bg="#2563eb",
                fg="white",
                command=command
            ).pack(
                side="left",
                padx=5
            )

    # ---------------- TABLE ----------------

    def create_table(self):

        frame = tk.Frame(
            self.window,
            bg="white"
        )

        frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        columns = (
            "attendance_id",
            "student_id",
            "date",
            "status"
        )

        self.table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "attendance_id": "Attendance ID",
            "student_id": "Student ID",
            "date": "Date",
            "status": "Status"
        }

        for column in columns:

            self.table.heading(
                column,
                text=headings[column]
            )

            self.table.column(
                column,
                width=180
            )

        scrollbar = ttk.Scrollbar(
            frame,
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

        self.table.bind(
            "<ButtonRelease-1>",
            self.select_attendance
        )

    # ---------------- ADD ----------------

    def add_attendance(self):

        values = [
            self.entries[label].get().strip()
            for label in self.entries
        ]

        if not values[1] or not values[2]:

            messagebox.showwarning(
                "Warning",
                "Student ID and Date are required."
            )

            return

        connection = get_connection()

        if connection is None:
            return

        try:

            cursor = connection.cursor()

            query = """
            INSERT INTO attendance
            (
                student_id,
                date,
                status
            )
            VALUES (%s,%s,%s)
            """

            cursor.execute(
                query,
                (
                    values[1],
                    values[2],
                    values[3]
                )
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Attendance added successfully."
            )

            self.clear_fields()
            self.load_attendance()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

        finally:

            cursor.close()
            connection.close()

    # ---------------- LOAD ----------------

    def load_attendance(self):

        for row in self.table.get_children():
            self.table.delete(row)

        connection = get_connection()

        if connection is None:
            return

        try:

            cursor = connection.cursor()

            cursor.execute(
                "SELECT * FROM attendance"
            )

            rows = cursor.fetchall()

            for row in rows:

                self.table.insert(
                    "",
                    "end",
                    values=row
                )

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

        finally:

            cursor.close()
            connection.close()

    # ---------------- SELECT ----------------

    def select_attendance(self, event):

        selected = self.table.focus()

        if not selected:
            return

        values = self.table.item(
            selected,
            "values"
        )

        labels = list(self.entries.keys())

        for index, label in enumerate(labels):

            self.entries[label].delete(
                0,
                tk.END
            )

            self.entries[label].insert(
                0,
                values[index]
            )

    # ---------------- UPDATE ----------------

    def update_attendance(self):

        attendance_id = self.entries[
            "Attendance ID"
        ].get().strip()

        if not attendance_id:

            messagebox.showwarning(
                "Warning",
                "Select an attendance record first."
            )

            return

        values = [
            self.entries[label].get().strip()
            for label in self.entries
        ]

        connection = get_connection()

        if connection is None:
            return

        try:

            cursor = connection.cursor()

            query = """
            UPDATE attendance SET
                student_id=%s,
                date=%s,
                status=%s
            WHERE attendance_id=%s
            """

            cursor.execute(
                query,
                (
                    values[1],
                    values[2],
                    values[3],
                    attendance_id
                )
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Attendance updated successfully."
            )

            self.clear_fields()
            self.load_attendance()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

        finally:

            cursor.close()
            connection.close()

    # ---------------- DELETE ----------------

    def delete_attendance(self):

        attendance_id = self.entries[
            "Attendance ID"
        ].get().strip()

        if not attendance_id:

            messagebox.showwarning(
                "Warning",
                "Select an attendance record first."
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this attendance?"
        )

        if not confirm:
            return

        connection = get_connection()

        if connection is None:
            return

        try:

            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM attendance WHERE attendance_id=%s",
                (attendance_id,)
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Attendance deleted successfully."
            )

            self.clear_fields()
            self.load_attendance()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

        finally:

            cursor.close()
            connection.close()

    # ---------------- CLEAR ----------------

    def clear_fields(self):

        for entry in self.entries.values():

            entry.delete(
                0,
                tk.END
            )


if __name__ == "__main__":

    root = tk.Tk()

    AttendanceSystem(root)

    root.mainloop()