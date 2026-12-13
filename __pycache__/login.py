import tkinter as tk
from tkinter import messagebox
from db import get_connection


class LoginSystem:

    def __init__(self, root, success_callback):

        self.root = root
        self.success_callback = success_callback

        # ================= WINDOW =================

        self.root.title("College Management System - Login")
        self.root.configure(bg="#ECF0F1")

        try:
            self.root.state("zoomed")
        except:
            self.root.geometry("1200x700")

        # ================= MAIN FRAME =================

        main_frame = tk.Frame(
            self.root,
            bg="#ECF0F1"
        )

        main_frame.pack(
            fill="both",
            expand=True
        )

        # ================= LOGIN BOX =================

        login_box = tk.Frame(
            main_frame,
            bg="white",
            width=450,
            height=500
        )

        login_box.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        login_box.pack_propagate(False)

        # ================= TITLE =================

        tk.Label(
            login_box,
            text="COLLEGE MANAGEMENT",
            font=("Arial", 22, "bold"),
            bg="white",
            fg="#174A7E"
        ).pack(pady=(40, 5))

        tk.Label(
            login_box,
            text="SYSTEM",
            font=("Arial", 22, "bold"),
            bg="white",
            fg="#174A7E"
        ).pack(pady=0)

        tk.Label(
            login_box,
            text="Admin Login",
            font=("Arial", 12),
            bg="white",
            fg="#777777"
        ).pack(pady=(5, 30))

        # ================= USERNAME =================

        tk.Label(
            login_box,
            text="Username",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#333333"
        ).pack(anchor="w", padx=60)

        self.username_entry = tk.Entry(
            login_box,
            font=("Arial", 12),
            width=30,
            relief="solid",
            bd=1
        )

        self.username_entry.pack(
            padx=60,
            pady=(5, 18),
            ipady=7
        )

        # ================= PASSWORD =================

        tk.Label(
            login_box,
            text="Password",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#333333"
        ).pack(anchor="w", padx=60)

        self.password_entry = tk.Entry(
            login_box,
            font=("Arial", 12),
            width=30,
            relief="solid",
            bd=1,
            show="*"
        )

        self.password_entry.pack(
            padx=60,
            pady=(5, 8),
            ipady=7
        )

        # ================= SHOW PASSWORD =================

        self.show_password = tk.BooleanVar()

        tk.Checkbutton(
            login_box,
            text="Show Password",
            variable=self.show_password,
            command=self.toggle_password,
            bg="white",
            activebackground="white",
            font=("Arial", 9)
        ).pack(
            anchor="w",
            padx=60
        )

        # ================= LOGIN BUTTON =================

        tk.Button(
            login_box,
            text="LOGIN",
            font=("Arial", 12, "bold"),
            bg="#174A7E",
            fg="white",
            activebackground="#12395F",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.login
        ).pack(
            fill="x",
            padx=60,
            pady=(25, 10),
            ipady=8
        )

        # ================= CLEAR BUTTON =================

        tk.Button(
            login_box,
            text="CLEAR",
            font=("Arial", 10, "bold"),
            bg="#DDDDDD",
            fg="#333333",
            relief="flat",
            cursor="hand2",
            command=self.clear
        ).pack(
            fill="x",
            padx=60,
            ipady=6
        )

        # ================= DEFAULT LOGIN =================

        tk.Label(
            login_box,
            text="Default Login: admin / admin123",
            font=("Arial", 9),
            bg="white",
            fg="#888888"
        ).pack(pady=15)

        # Enter key

        self.root.bind(
            "<Return>",
            lambda event: self.login()
        )

        self.username_entry.focus()

    # =====================================================
    # LOGIN FUNCTION
    # =====================================================

    def login(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if username == "":
            messagebox.showwarning(
                "Login",
                "Please enter username."
            )
            self.username_entry.focus()
            return

        if password == "":
            messagebox.showwarning(
                "Login",
                "Please enter password."
            )
            self.password_entry.focus()
            return

        # =================================================
        # DATABASE LOGIN
        # =================================================

        try:

            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT * FROM users
                WHERE username = %s
                AND password = %s
                """,
                (username, password)
            )

            result = cursor.fetchone()

            cursor.close()
            conn.close()

            if result:

                messagebox.showinfo(
                    "Login Successful",
                    "Welcome to College Management System!"
                )

                # VERY IMPORTANT
                self.success_callback()

            else:

                messagebox.showerror(
                    "Login Failed",
                    "Invalid username or password."
                )

        except Exception as e:

            # Temporary default login
            # agar users table/database me problem ho

            if username == "admin" and password == "admin123":

                messagebox.showinfo(
                    "Login Successful",
                    "Welcome Admin!"
                )

                self.success_callback()

            else:

                messagebox.showerror(
                    "Database/Login Error",
                    str(e)
                )

    # =====================================================
    # SHOW/HIDE PASSWORD
    # =====================================================

    def toggle_password(self):

        if self.show_password.get():

            self.password_entry.config(
                show=""
            )

        else:

            self.password_entry.config(
                show="*"
            )

    # =====================================================
    # CLEAR
    # =====================================================

    def clear(self):

        self.username_entry.delete(
            0,
            tk.END
        )

        self.password_entry.delete(
            0,
            tk.END
        )

        self.username_entry.focus()