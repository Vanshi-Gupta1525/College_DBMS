import tkinter as tk
from tkinter import messagebox

from login import LoginSystem
from dashboard import Dashboard


class CollegeManagementSystem:
  
    def __init__(self, root):

        self.root = root

        self.root.title(
            "College Management System"
        )

        try:
            self.root.state("zoomed")
        except:
            self.root.geometry("1200x700")

        self.show_login()

    # ==========================================
    # LOGIN
    # ==========================================

    def show_login(self):

        for widget in self.root.winfo_children():
            widget.destroy()

        try:

            LoginSystem(
                self.root,
                self.login_success
            )

        except Exception as e:

            messagebox.showerror(
                "Login Error",
                str(e)
            )

    # ==========================================
    # LOGIN SUCCESS
    # ==========================================

    def login_success(self):

        for widget in self.root.winfo_children():
            widget.destroy()

        try:

            Dashboard(
                self.root
            )

        except Exception as e:

            messagebox.showerror(
                "Dashboard Error",
                str(e)
            )


# ==============================================
# START
# ==============================================

if __name__ == "__main__":

    root = tk.Tk()

    app = CollegeManagementSystem(root)

    root.mainloop()