import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection


class  LibrarySystem:

    def __init__(self, parent):

        self.window = tk.Toplevel(parent)
        self.window.title("Library Management")
        self.window.geometry("1100x650")
        self.window.configure(bg="#f3f4f6")

        self.create_form()
        self.create_table()
        self.load_library()

    # ---------------- FORM ----------------

    def create_form(self):

        form = tk.LabelFrame(
            self.window,
            text="Library Information",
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
            "Issue ID",
            "Student ID",
            "Book Name",
            "Issue Date",
            "Return Date",
            "Status"
        ]

        self.entries = {}

        for index, label in enumerate(labels):

            row = index // 3
            col = (index % 3) * 2

            tk.Label(
                form,
                text=label,
                bg="white",
                font=("Arial", 10, "bold")
            ).grid(
                row=row * 2,
                column=col,
                padx=5,
                pady=5,
                sticky="w"
            )

            if label == "Status":

                entry = ttk.Combobox(
                    form,
                    values=[
                        "Issued",
                        "Returned",
                        "Late"
                    ],
                    width=20
                )

            else:

                entry = tk.Entry(
                    form,
                    width=22
                )

            entry.grid(
                row=row * 2 + 1,
                column=col,
                padx=5,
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
            ("Add", self.add_book),
            ("Update", self.update_book),
            ("Delete", self.delete_book),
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
            "issue_id",
            "student_id",
            "book_name",
            "issue_date",
            "return_date",
            "status"
        )

        self.table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "issue_id": "Issue ID",
            "student_id": "Student ID",
            "book_name": "Book Name",
            "issue_date": "Issue Date",
            "return_date": "Return Date",
            "status": "Status"
        }

        for column in columns:

            self.table.heading(
                column,
                text=headings[column]
            )

            self.table.column(
                column,
                width=160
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
            self.select_book
        )

    # ---------------- ADD ----------------

    def add_book(self):

        values = [
            self.entries[label].get().strip()
            for label in self.entries
        ]

        if not values[1] or not values[2]:

            messagebox.showwarning(
                "Warning",
                "Student ID and Book Name are required."
            )

            return

        connection = get_connection()

        if connection is None:
            return

        try:

            cursor = connection.cursor()

            query = """
            INSERT INTO library
            (
                student_id,
                book_name,
                issue_date,
                return_date,
                status
            )
            VALUES (%s,%s,%s,%s,%s)
            """

            cursor.execute(
                query,
                (
                    values[1],
                    values[2],
                    values[3],
                    values[4],
                    values[5]
                )
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Book issue record added successfully."
            )

            self.clear_fields()
            self.load_library()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

        finally:

            cursor.close()
            connection.close()

    # ---------------- LOAD ----------------

    def load_library(self):

        for row in self.table.get_children():
            self.table.delete(row)

        connection = get_connection()

        if connection is None:
            return

        try:

            cursor = connection.cursor()

            cursor.execute(
                "SELECT * FROM library"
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

    def select_book(self, event):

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

    def update_book(self):

        issue_id = self.entries[
            "Issue ID"
        ].get().strip()

        if not issue_id:

            messagebox.showwarning(
                "Warning",
                "Select a library record first."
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
            UPDATE library SET
                student_id=%s,
                book_name=%s,
                issue_date=%s,
                return_date=%s,
                status=%s
            WHERE issue_id=%s
            """

            cursor.execute(
                query,
                (
                    values[1],
                    values[2],
                    values[3],
                    values[4],
                    values[5],
                    issue_id
                )
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Library record updated successfully."
            )

            self.clear_fields()
            self.load_library()

        except Exception as e:

            messagebox.showerror(
                "Error",
                str(e)
            )

        finally:

            cursor.close()
            connection.close()

    # ---------------- DELETE ----------------

    def delete_book(self):

        issue_id = self.entries[
            "Issue ID"
        ].get().strip()

        if not issue_id:

            messagebox.showwarning(
                "Warning",
                "Select a library record first."
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this record?"
        )

        if not confirm:
            return

        connection = get_connection()

        if connection is None:
            return

        try:

            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM library WHERE issue_id=%s",
                (issue_id,)
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Library record deleted successfully."
            )

            self.clear_fields()
            self.load_library()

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

    LibrarySystem(root)

    root.mainloop()