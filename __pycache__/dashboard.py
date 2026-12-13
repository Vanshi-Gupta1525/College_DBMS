import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from db import get_connection


class Dashboard:

    def __init__(self, parent=None, logout_callback=None):

        self.logout_callback = logout_callback

        # =====================================================
        # WINDOW
        # =====================================================

        if parent is not None:
            self.window = parent
        else:
            self.window = tk.Tk()

        self.window.title(
            "College Management System - Dashboard"
        )

        # Laptop screen ke liye
        self.window.geometry("1280x720")

        try:
            self.window.state("zoomed")
        except:
            pass

        self.window.configure(
            bg="#F4F6F8"
        )

        # =====================================================
        # COLORS
        # =====================================================

        self.sidebar_color = "#07182E"
        self.header_color = "#08204A"
        self.bg_color = "#F4F6F8"

        self.blue = "#2563EB"
        self.green = "#16A34A"
        self.purple = "#4F24C9"
        self.orange = "#E87508"

        # =====================================================
        # CREATE UI
        # =====================================================

        self.create_header()

        self.create_sidebar()

        self.create_content()

        # =====================================================
        # LOAD DASHBOARD DATA
        # =====================================================

        self.refresh_dashboard()

        # =====================================================
        # WINDOW RESIZE
        # =====================================================

        self.window.bind(
            "<Configure>",
            self.on_resize
        )

    # =========================================================
    # HEADER
    # =========================================================

    def create_header(self):

        self.header = tk.Frame(
            self.window,
            bg=self.header_color,
            height=75
        )

        self.header.pack(
            side="top",
            fill="x"
        )

        self.header.pack_propagate(False)

        # -----------------------------------------------------
        # LOGO
        # -----------------------------------------------------

        tk.Label(
            self.header,
            text="⌂",
            font=("Arial", 27, "bold"),
            bg=self.header_color,
            fg="white"
        ).pack(
            side="left",
            padx=(25, 10)
        )

        # -----------------------------------------------------
        # TITLE
        # -----------------------------------------------------

        tk.Label(
            self.header,
            text="COLLEGE MANAGEMENT SYSTEM",
            font=("Arial", 21, "bold"),
            bg=self.header_color,
            fg="white"
        ).pack(
            side="left"
        )

        # -----------------------------------------------------
        # RIGHT AREA
        # -----------------------------------------------------

        right_frame = tk.Frame(
            self.header,
            bg=self.header_color
        )

        right_frame.pack(
            side="right",
            padx=25
        )

        # Notification
        tk.Label(
            right_frame,
            text="🔔",
            font=("Arial", 17),
            bg=self.header_color,
            fg="white"
        ).pack(
            side="left",
            padx=15
        )

        # Logout
        tk.Button(
            right_frame,
            text="↪ Logout",
            font=("Arial", 10, "bold"),
            bg="#DC3545",
            fg="white",
            activebackground="#B91C1C",
            activeforeground="white",
            bd=0,
            padx=18,
            pady=8,
            cursor="hand2",
            command=self.logout
        ).pack(
            side="left"
        )

    # =========================================================
    # SIDEBAR
    # =========================================================

    def create_sidebar(self):

        self.sidebar = tk.Frame(
            self.window,
            bg=self.sidebar_color,
            width=225
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        # -----------------------------------------------------
        # MENU
        # -----------------------------------------------------

        tk.Label(
            self.sidebar,
            text="MENU",
            font=("Arial", 10, "bold"),
            bg=self.sidebar_color,
            fg="#AEB8C7"
        ).pack(
            anchor="w",
            padx=25,
            pady=(25, 15)
        )

        # -----------------------------------------------------
        # MENU ITEMS
        # -----------------------------------------------------

        menu_items = [

            ("▦", "Dashboard", self.show_dashboard),

            ("♟", "Students", self.open_students),

            ("♟", "Teachers", self.open_teachers),

            ("▤", "Courses", self.open_courses),

            ("₹", "Fees", self.open_fees),

            ("▣", "Attendance", self.open_attendance),

            ("▥", "Results", self.open_results),

            ("▯", "Library", self.open_library),

            ("▤", "Reports", self.open_reports)

        ]

        self.menu_buttons = {}

        for icon, text, command in menu_items:

            button = tk.Button(
                self.sidebar,
                text=f"  {icon}    {text}",
                font=("Arial", 10, "bold"),
                anchor="w",
                bg=self.sidebar_color,
                fg="#E5E7EB",
                activebackground="#17418A",
                activeforeground="white",
                bd=0,
                relief="flat",
                cursor="hand2",
                padx=15,
                pady=10,
                command=command
            )

            button.pack(
                fill="x",
                padx=10,
                pady=2
            )

            self.menu_buttons[text] = button

        self.set_active_menu(
            "Dashboard"
        )

    # =========================================================
    # CONTENT AREA
    # =========================================================

    def create_content(self):

        self.content = tk.Frame(
            self.window,
            bg=self.bg_color
        )

        self.content.pack(
            side="left",
            fill="both",
            expand=True
        )

        # =====================================================
        # TITLE AREA
        # =====================================================

        title_frame = tk.Frame(
            self.content,
            bg=self.bg_color,
            height=82
        )

        title_frame.pack(
            fill="x",
            padx=28,
            pady=(18, 0)
        )

        title_frame.pack_propagate(False)

        # Dashboard title
        tk.Label(
            title_frame,
            text="Dashboard",
            font=("Arial", 26, "bold"),
            bg=self.bg_color,
            fg="#172033"
        ).place(
            x=0,
            y=0
        )

        # Subtitle
        tk.Label(
            title_frame,
            text="College Management System Overview",
            font=("Arial", 10),
            bg=self.bg_color,
            fg="#7B8494"
        ).place(
            x=2,
            y=43
        )

        # Date
        date_text = datetime.now().strftime(
            "%d %B %Y"
        )

        tk.Label(
            title_frame,
            text=f"▣  {date_text}",
            font=("Arial", 10),
            bg=self.bg_color,
            fg="#6B7280"
        ).pack(
            side="right",
            pady=10
        )

        # =====================================================
        # STAT CARDS
        # =====================================================

        self.cards_frame = tk.Frame(
            self.content,
            bg=self.bg_color
        )

        self.cards_frame.pack(
            fill="x",
            padx=28,
            pady=(0, 18)
        )

        # Students
        self.student_card = self.create_card(
            self.cards_frame,
            "STUDENTS",
            "0",
            "Total Students",
            self.blue,
            "♟"
        )

        # Teachers
        self.teacher_card = self.create_card(
            self.cards_frame,
            "TEACHERS",
            "0",
            "Total Teachers",
            self.green,
            "♟"
        )

        # Courses
        self.course_card = self.create_card(
            self.cards_frame,
            "COURSES",
            "0",
            "Total Courses",
            self.purple,
            "▤"
        )

        # Fees
        self.fee_card = self.create_card(
            self.cards_frame,
            "FEES",
            "0",
            "Pending Fees",
            self.orange,
            "₹"
        )

        # =====================================================
        # LOWER AREA
        # =====================================================

        lower_frame = tk.Frame(
            self.content,
            bg=self.bg_color
        )

        lower_frame.pack(
            fill="both",
            expand=True,
            padx=28,
            pady=(0, 8)
        )

        # =====================================================
        # SYSTEM OVERVIEW
        # =====================================================

        self.overview_frame = tk.Frame(
            lower_frame,
            bg="white",
            bd=1,
            relief="solid"
        )

        self.overview_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 8)
        )

        tk.Label(
            self.overview_frame,
            text="System Overview",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#172033"
        ).pack(
            anchor="w",
            padx=18,
            pady=(14, 5)
        )

        self.chart = tk.Canvas(
            self.overview_frame,
            bg="white",
            highlightthickness=0
        )

        self.chart.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=5
        )

        # =====================================================
        # QUICK ACTIONS
        # =====================================================

        self.quick_frame = tk.Frame(
            lower_frame,
            bg="white",
            bd=1,
            relief="solid",
            width=310
        )

        self.quick_frame.pack(
            side="right",
            fill="both",
            padx=(8, 0)
        )

        self.quick_frame.pack_propagate(False)

        tk.Label(
            self.quick_frame,
            text="Quick Actions",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#172033"
        ).pack(
            anchor="w",
            padx=18,
            pady=(14, 8)
        )

        self.quick_action(
            "♟",
            "Add New Student",
            self.open_students,
            "#2563EB"
        )

        self.quick_action(
            "♟",
            "Add New Teacher",
            self.open_teachers,
            "#16A34A"
        )

        self.quick_action(
            "▤",
            "Add New Course",
            self.open_courses,
            "#4F24C9"
        )

        self.quick_action(
            "₹",
            "Manage Fees",
            self.open_fees,
            "#E87508"
        )

        self.quick_action(
            "▤",
            "Generate Report",
            self.open_reports,
            "#D97706"
        )

        # =====================================================
        # FOOTER
        # =====================================================

        tk.Label(
            self.content,
            text="© 2026 College Management System. All rights reserved.",
            font=("Arial", 8),
            bg=self.bg_color,
            fg="#7B8494"
        ).pack(
            side="bottom",
            pady=4
        )

    # =========================================================
    # CREATE CARD
    # =========================================================

    def create_card(
        self,
        parent,
        title,
        value,
        subtitle,
        color,
        icon
    ):

        card = tk.Frame(
            parent,
            bg=color,
            height=145
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )

        card.pack_propagate(False)

        # Title
        tk.Label(
            card,
            text=title,
            font=("Arial", 10, "bold"),
            bg=color,
            fg="white"
        ).place(
            x=20,
            y=20
        )

        # Value
        value_label = tk.Label(
            card,
            text=value,
            font=("Arial", 27, "bold"),
            bg=color,
            fg="white"
        )

        value_label.place(
            x=20,
            y=48
        )

        # Subtitle
        tk.Label(
            card,
            text=subtitle,
            font=("Arial", 9),
            bg=color,
            fg="white"
        ).place(
            x=20,
            y=100
        )

        # Icon
        icon_canvas = tk.Canvas(
            card,
            width=60,
            height=60,
            bg=color,
            highlightthickness=0
        )

        icon_canvas.place(
            relx=0.85,
            rely=0.52,
            anchor="center"
        )

        icon_canvas.create_oval(
            4,
            4,
            56,
            56,
            fill="white",
            outline=""
        )

        icon_canvas.create_text(
            30,
            30,
            text=icon,
            font=("Arial", 20, "bold"),
            fill=color
        )

        return value_label

    # =========================================================
    # QUICK ACTION
    # =========================================================

    def quick_action(
        self,
        icon,
        text,
        command,
        color
    ):

        frame = tk.Frame(
            self.quick_frame,
            bg="white",
            height=52,
            cursor="hand2"
        )

        frame.pack(
            fill="x",
            padx=12,
            pady=2
        )

        frame.pack_propagate(False)

        icon_label = tk.Label(
            frame,
            text=icon,
            font=("Arial", 16, "bold"),
            bg="white",
            fg=color
        )

        icon_label.pack(
            side="left",
            padx=8
        )

        text_label = tk.Label(
            frame,
            text=text,
            font=("Arial", 9, "bold"),
            bg="white",
            fg="#374151"
        )

        text_label.pack(
            side="left"
        )

        arrow = tk.Label(
            frame,
            text="›",
            font=("Arial", 18),
            bg="white",
            fg="#9CA3AF"
        )

        arrow.pack(
            side="right",
            padx=8
        )

        # Make complete row clickable
        for widget in (
            frame,
            icon_label,
            text_label,
            arrow
        ):

            widget.bind(
                "<Button-1>",
                lambda event, cmd=command: cmd()
            )

    # =========================================================
    # DATABASE COUNT
    # =========================================================

    def get_count(self, table):

        connection = None
        cursor = None

        try:

            connection = get_connection()

            if connection is None:
                return 0

            cursor = connection.cursor()

            cursor.execute(
                f"SELECT COUNT(*) FROM `{table}`"
            )

            result = cursor.fetchone()

            if result:
                return result[0]

            return 0

        except Exception:

            return 0

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

    # =========================================================
    # PENDING FEES
    # =========================================================

    def get_pending_fees(self):

        connection = None
        cursor = None

        try:

            connection = get_connection()

            if connection is None:
                return 0

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM fees
                WHERE status IN ('Pending', 'Partial')
                """
            )

            result = cursor.fetchone()

            if result:
                return result[0]

            return 0

        except Exception:

            return 0

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

    # =========================================================
    # REFRESH DASHBOARD
    # =========================================================

    def refresh_dashboard(self):

        students = self.get_count(
            "students"
        )

        teachers = self.get_count(
            "teachers"
        )

        courses = self.get_count(
            "courses"
        )

        pending = self.get_pending_fees()

        # Update cards
        self.student_card.config(
            text=str(students)
        )

        self.teacher_card.config(
            text=str(teachers)
        )

        self.course_card.config(
            text=str(courses)
        )

        self.fee_card.config(
            text=str(pending)
        )

        self.draw_chart(
            students,
            teachers,
            courses,
            pending
        )

    # =========================================================
    # DRAW CHART
    # =========================================================

    def draw_chart(
        self,
        students,
        teachers,
        courses,
        fees
    ):

        if not hasattr(self, "chart"):
            return

        self.chart.delete(
            "all"
        )

        self.chart.update_idletasks()

        width = self.chart.winfo_width()
        height = self.chart.winfo_height()

        if width < 200:
            width = 500

        if height < 150:
            height = 220

        values = [
            students,
            teachers,
            courses,
            fees
        ]

        labels = [
            "Students",
            "Teachers",
            "Courses",
            "Fees"
        ]

        max_value = max(
            max(values),
            5
        )

        left = 55
        right = width - 25
        top = 20
        bottom = height - 40

        chart_width = right - left
        chart_height = bottom - top

        # =====================================================
        # GRID LINES
        # =====================================================

        for i in range(5):

            y = bottom - (
                chart_height * i / 4
            )

            self.chart.create_line(
                left,
                y,
                right,
                y,
                fill="#E5E7EB"
            )

            grid_value = int(
                max_value * i / 4
            )

            self.chart.create_text(
                30,
                y,
                text=str(grid_value),
                font=("Arial", 8),
                fill="#6B7280"
            )

        # =====================================================
        # POINTS
        # =====================================================

        points = []

        for i, value in enumerate(values):

            x = left + (
                chart_width * i /
                (len(values) - 1)
            )

            y = bottom - (
                value /
                max_value *
                chart_height
            )

            points.append(
                (x, y)
            )

        # =====================================================
        # AREA
        # =====================================================

        polygon_points = [
            left,
            bottom
        ]

        for x, y in points:

            polygon_points.extend(
                [x, y]
            )

        polygon_points.extend(
            [
                right,
                bottom
            ]
        )

        self.chart.create_polygon(
            polygon_points,
            fill="#DBEAFE",
            outline=""
        )

        # =====================================================
        # LINE
        # =====================================================

        for i in range(
            len(points) - 1
        ):

            self.chart.create_line(
                points[i][0],
                points[i][1],
                points[i + 1][0],
                points[i + 1][1],
                fill="#2563EB",
                width=3
            )

        # =====================================================
        # POINTS + LABELS
        # =====================================================

        for i, (x, y) in enumerate(points):

            self.chart.create_oval(
                x - 5,
                y - 5,
                x + 5,
                y + 5,
                fill="#2563EB",
                outline="white",
                width=2
            )

            self.chart.create_text(
                x,
                y - 15,
                text=str(values[i]),
                font=("Arial", 9, "bold"),
                fill="#1E40AF"
            )

            self.chart.create_text(
                x,
                bottom + 20,
                text=labels[i],
                font=("Arial", 8),
                fill="#6B7280"
            )

    # =========================================================
    # ACTIVE MENU
    # =========================================================

    def set_active_menu(self, active):

        for name, button in self.menu_buttons.items():

            if name == active:

                button.configure(
                    bg="#17418A",
                    fg="white"
                )

            else:

                button.configure(
                    bg=self.sidebar_color,
                    fg="#E5E7EB"
                )

    # =========================================================
    # SHOW DASHBOARD
    # =========================================================

    def show_dashboard(self):

        self.set_active_menu(
            "Dashboard"
        )

        self.refresh_dashboard()

    # =========================================================
    # OPEN STUDENTS
    # =========================================================

    def open_students(self):

        self.set_active_menu(
            "Students"
        )

        try:

            from student import StudentSystem

            StudentSystem(
                self.window
            )

        except Exception as e:

            messagebox.showerror(
                "Student Error",
                str(e)
            )

    # =========================================================
    # OPEN TEACHERS
    # =========================================================

    def open_teachers(self):

        self.set_active_menu(
            "Teachers"
        )

        try:

            from teacher import TeacherSystem

            TeacherSystem(
                self.window
            )

        except Exception as e:

            messagebox.showerror(
                "Teacher Error",
                str(e)
            )

    # =========================================================
    # OPEN COURSES
    # =========================================================

    def open_courses(self):

        self.set_active_menu(
            "Courses"
        )

        try:

            from course import CourseSystem

            CourseSystem(
                self.window
            )

        except Exception as e:

            messagebox.showerror(
                "Course Error",
                str(e)
            )

    # =========================================================
    # OPEN FEES
    # =========================================================

    def open_fees(self):

        self.set_active_menu(
            "Fees"
        )

        try:

            from fees import FeesSystem

            FeesSystem(
                self.window
            )

        except Exception as e:

            messagebox.showerror(
                "Fee Error",
                str(e)
            )

    # =========================================================
    # OPEN ATTENDANCE
    # =========================================================

    def open_attendance(self):

        self.set_active_menu(
            "Attendance"
        )

        try:

            from attendance import AttendanceSystem

            AttendanceSystem(
                self.window
            )

        except Exception as e:

            messagebox.showerror(
                "Attendance Error",
                str(e)
            )

    # =========================================================
    # OPEN RESULTS
    # =========================================================

    def open_results(self):

        self.set_active_menu(
            "Results"
        )

        try:

            from result import ResultSystem

            ResultSystem(
                self.window
            )

        except Exception as e:

            messagebox.showerror(
                "Result Error",
                str(e)
            )

    # =========================================================
    # OPEN LIBRARY
    # =========================================================

    def open_library(self):

        self.set_active_menu(
            "Library"
        )

        try:

            from library import LibrarySystem

            LibrarySystem(
                self.window
            )

        except Exception as e:

            messagebox.showerror(
                "Library Error",
                str(e)
            )

    # =========================================================
    # OPEN REPORTS
    # =========================================================

    def open_reports(self):

        self.set_active_menu(
            "Reports"
        )

        try:

            # Pehle report.py try hoga
            try:

                from report import ReportsSystem

            except ImportError:

                # Agar file reports.py hai
                from reports import ReportsSystem

            ReportsSystem(
                self.window
            )

        except Exception as e:

            messagebox.showerror(
                "Report Error",
                str(e)
            )

    # =========================================================
    # LOGOUT
    # =========================================================

    def logout(self):

        confirm = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?"
        )

        if not confirm:
            return

        try:

            if self.logout_callback:

                self.logout_callback()

            else:

                self.window.destroy()

        except Exception:

            self.window.destroy()

    # =========================================================
    # RESIZE
    # =========================================================

    def on_resize(self, event=None):

        try:

            if hasattr(
                self,
                "chart"
            ):

                self.after_resize()

        except:

            pass

    def after_resize(self):

        # Sirf chart redraw hoga.
        # Resize ke time baar-baar MySQL query nahi chalegi.

        try:

            self.chart.after(
                100,
                self.redraw_current_chart
            )

        except:

            pass

    def redraw_current_chart(self):

        try:

            students = int(
                self.student_card.cget("text")
            )

            teachers = int(
                self.teacher_card.cget("text")
            )

            courses = int(
                self.course_card.cget("text")
            )

            fees = int(
                self.fee_card.cget("text")
            )

            self.draw_chart(
                students,
                teachers,
                courses,
                fees
            )

        except:

            pass


# =============================================================
# COMPATIBILITY
# =============================================================
# Agar kisi old file mein DashboardSystem use ho raha hai,
# to woh bhi chalega.

DashboardSystem = Dashboard


# =============================================================
# RUN DIRECTLY
# =============================================================

if __name__ == "__main__":

    root = tk.Tk()

    Dashboard(root)

    root.mainloop()