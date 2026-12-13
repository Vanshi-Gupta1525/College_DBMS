






import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
import re
import os
import shutil

try:
    from tkcalendar import Calendar
except ImportError:
    Calendar = None

try:
    from PIL import Image, ImageTk, ImageOps
except ImportError:
    Image = None
    ImageTk = None
    ImageOps = None

from db import get_connection


# =============================================================
# PROFESSIONAL COLLEGE DBMS THEME
# =============================================================
BG = "#F4F7FB"
HEADER = "#0B3B78"
HEADER_DARK = "#082B59"
SIDEBAR = "#0D376B"
PRIMARY = "#1976D2"
PRIMARY_HOVER = "#1565C0"
SUCCESS = "#2EAD67"
SUCCESS_HOVER = "#238B52"
DANGER = "#E53935"
DANGER_HOVER = "#C62828"
SECONDARY = "#667085"
SECONDARY_HOVER = "#475467"
WHITE = "#FFFFFF"
TEXT = "#17324D"
MUTED = "#667085"
BORDER = "#D8E2EF"
LIGHT_BLUE = "#EAF3FF"
INPUT_BG = "#FFFFFF"
ERROR = "#C62828"
INFO = "#0B4F91"

FONT = "Arial"

PHOTO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "student_photos")
os.makedirs(PHOTO_DIR, exist_ok=True)


class StudentSystem:
    """
    Complete Student Management Module.

    Flow:
        Dashboard -> Student ->
        Add / Update / Search / Delete / Refresh / Clear

    Retained features:
        - Automatic Student ID: 1, 2, 3...
        - Age field removed from GUI and SQL operations.
        - DOB and Admission Date calendar picker.
        - Calendar does not close the Add/Update window.
        - Tkinter validatecommand live validation.
        - Visible validation messages.
        - Normal Windows title bar with Minimize/Maximize/Close.
        - MySQL database using db.get_connection().

    New feature:
        - Student photo selection and preview.
        - Photo is copied to student_photos/ using Student ID.
        - Photo path is stored in the students.photo column.
        - Update can replace the existing photo.
        - Delete removes the student's saved photo when possible.
        - Student Records table shows a photo thumbnail.
    """

    def __init__(self, parent):
        self.parent = parent

        self.window = tk.Toplevel(parent)
        self.window.title("Student Management")
        self.window.overrideredirect(False)
        self.window.configure(bg=BG)

        # Keep the management window compact, but allow Windows
        # Minimize / Maximize / Restore / Close controls.
        self.window.geometry("980x650")
        self.window.minsize(850, 600)
        self.window.resizable(True, True)
        self.window.transient(parent)
        self.window.protocol("WM_DELETE_WINDOW", self.close)

        self._configure_ttk_style()
        self._build_management_window()

    # =========================================================
    # COMMON STYLE
    # =========================================================
    def _configure_ttk_style(self):
        style = ttk.Style(self.window)

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Student.TCombobox",
            fieldbackground=INPUT_BG,
            background=INPUT_BG,
            foreground=TEXT,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
            padding=6,
            font=(FONT, 10),
        )

        style.map(
            "Student.TCombobox",
            fieldbackground=[("readonly", INPUT_BG)],
            foreground=[("readonly", TEXT)],
        )

        style.configure(
            "Student.Treeview",
            background=WHITE,
            fieldbackground=WHITE,
            foreground=TEXT,
            rowheight=58,
            font=(FONT, 9),
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
        )

        style.configure(
            "Student.Treeview.Heading",
            background=HEADER,
            foreground=WHITE,
            font=(FONT, 9, "bold"),
            relief="flat",
            padding=8,
        )

        style.map(
            "Student.Treeview",
            background=[("selected", "#DCEBFF")],
            foreground=[("selected", TEXT)],
        )

    def _button(self, parent, text, command, bg=PRIMARY, width=18, height=2):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=(FONT, 11, "bold"),
            width=width,
            height=height,
            bg=bg,
            fg=WHITE,
            activebackground=self._active_color(bg),
            activeforeground=WHITE,
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=8,
            pady=5,
        )

    @staticmethod
    def _active_color(color):
        return {
            PRIMARY: PRIMARY_HOVER,
            SUCCESS: SUCCESS_HOVER,
            DANGER: DANGER_HOVER,
            SECONDARY: SECONDARY_HOVER,
        }.get(color, color)

    def _make_header(self, parent, title, subtitle):
        header = tk.Frame(parent, bg=HEADER, height=88)
        header.pack(fill="x")
        header.pack_propagate(False)

        left = tk.Frame(header, bg=HEADER)
        left.pack(side="left", fill="both", expand=True, padx=28)

        tk.Label(
            left,
            text="▰  " + title,
            font=(FONT, 22, "bold"),
            bg=HEADER,
            fg=WHITE,
        ).pack(anchor="w", pady=(13, 0))

        tk.Label(
            left,
            text=subtitle,
            font=(FONT, 10),
            bg=HEADER,
            fg="#D8E9FB",
        ).pack(anchor="w", pady=(1, 0))

    # =========================================================
    # STUDENT MANAGEMENT WINDOW
    # =========================================================
    def _build_management_window(self):
        self._make_header(
            self.window,
            "STUDENT MANAGEMENT",
            "Select an operation to manage student records",
        )

        body = tk.Frame(self.window, bg=BG)
        body.pack(fill="both", expand=True)

        title = tk.Label(
            body,
            text="Student Operations",
            font=(FONT, 23, "bold"),
            bg=BG,
            fg=TEXT,
        )
        title.pack(anchor="w", padx=30, pady=(24, 3))

        tk.Label(
            body,
            text="Choose an operation to continue",
            font=(FONT, 10),
            bg=BG,
            fg=MUTED,
        ).pack(anchor="w", padx=32, pady=(0, 18))

        button_area = tk.Frame(body, bg=BG)
        button_area.pack(fill="x", padx=28)

        for col in range(2):
            button_area.grid_columnconfigure(col, weight=1)

        operations = [
            ("＋  ADD", "Add new student", self.open_add_window, SUCCESS),
            ("✎  UPDATE", "Update student information", self.open_update_window, PRIMARY),
            ("⌕  SEARCH", "Search student records", self.open_search_window, PRIMARY),
            ("▣  DELETE", "Delete a student entry", self.open_delete_window, DANGER),
            ("↻  RECORD", "Refresh student data", self.open_refresh_window, PRIMARY),
            ("✧  CLEAR", "Clear student form fields", self.open_clear_window, SECONDARY),
        ]

        for index, (title_text, desc, command, color) in enumerate(operations):
            row = index // 2
            col = index % 2

            card = tk.Frame(
                button_area,
                bg=WHITE,
                highlightbackground=BORDER,
                highlightthickness=1,
            )
            card.grid(
                row=row,
                column=col,
                sticky="nsew",
                padx=8,
                pady=8,
                ipady=7,
            )

            card.grid_columnconfigure(0, weight=1)

            tk.Label(
                card,
                text=title_text,
                font=(FONT, 16, "bold"),
                bg=WHITE,
                fg=color,
            ).grid(row=0, column=0, sticky="w", padx=20, pady=(13, 1))

            tk.Label(
                card,
                text=desc,
                font=(FONT, 9),
                bg=WHITE,
                fg=MUTED,
            ).grid(row=1, column=0, sticky="w", padx=20, pady=(0, 9))

            self._button(
                card,
                "OPEN",
                command,
                bg=color,
                width=12,
                height=1,
            ).grid(row=0, column=1, rowspan=2, padx=(5, 18), pady=9)

        close = self._button(
            body,
            "✕  CLOSE",
            self.close,
            DANGER,
            width=16,
            height=1,
        )
        close.pack(pady=(18, 10))

        tk.Label(
            body,
            text="College DBMS  •  Student Management  •  Ready",
            font=(FONT, 8),
            bg=BG,
            fg=MUTED,
        ).pack(pady=(0, 8))

    # =========================================================
    # DATABASE
    # =========================================================
    def ensure_student_table(self, show_error=True):
        connection = get_connection()
        if connection is None:
            return False

        cursor = None
        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    student_id VARCHAR(20) PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    father_name VARCHAR(100),
                    mother_name VARCHAR(100),
                    dob DATE,
                    admission_date DATE,
                    gender VARCHAR(20),
                    course VARCHAR(100),
                    department VARCHAR(100),
                    session VARCHAR(20),
                    mobile VARCHAR(20),
                    father_mobile VARCHAR(20),
                    aadhar_no VARCHAR(12),
                    email VARCHAR(100),
                    address VARCHAR(255),
                    photo VARCHAR(500),
                    aadhar_photo VARCHAR(500)
                )
                """
            )

            cursor.execute("SHOW COLUMNS FROM students")
            existing = {str(row[0]).lower() for row in cursor.fetchall()}

            # Migrate the old Semester column to Session without losing data.
            # If an older database already has `semester` and does not yet have
            # `session`, rename it. If both exist, keep the old column as a
            # legacy column but use `session` everywhere in this application.
            if "semester" in existing and "session" not in existing:
                cursor.execute(
                    "ALTER TABLE students CHANGE COLUMN semester session VARCHAR(50)"
                )
                existing.remove("semester")
                existing.add("session")

            required = {
                "name": "VARCHAR(100)",
                "father_name": "VARCHAR(100)",
                "mother_name": "VARCHAR(100)",
                "dob": "DATE",
                "admission_date": "DATE",
                "gender": "VARCHAR(20)",
                "course": "VARCHAR(100)",
                "department": "VARCHAR(100)",
                "session": "VARCHAR(20)",
                "mobile": "VARCHAR(20)",
                "father_mobile": "VARCHAR(20)",
                "aadhar_no": "VARCHAR(12)",
                "email": "VARCHAR(100)",
                "address": "VARCHAR(255)",
                "photo": "VARCHAR(500)",
                "aadhar_photo": "VARCHAR(500)",
            }

            for column, datatype in required.items():
                if column not in existing:
                    cursor.execute(
                        f"ALTER TABLE students ADD COLUMN {column} {datatype}"
                    )

            connection.commit()
            return True

        except Exception as exc:
            try:
                connection.rollback()
            except Exception:
                pass

            if show_error:
                messagebox.showerror(
                    "Database Error",
                    str(exc),
                    parent=self.window,
                )
            return False

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def generate_student_id(self):
        if not self.ensure_student_table():
            return None

        connection = get_connection()
        if connection is None:
            return None

        cursor = None
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT student_id FROM students")
            used = set()

            for row in cursor.fetchall():
                try:
                    value = int(str(row[0]).strip())
                    if value > 0:
                        used.add(value)
                except (TypeError, ValueError):
                    continue

            number = 1
            while number in used:
                number += 1

            return str(number)

        except Exception as exc:
            messagebox.showerror(
                "Student ID Error",
                str(exc),
                parent=self.window,
            )
            return None

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # =========================================================
    # VALIDATION COMMANDS
    # =========================================================
    @staticmethod
    def validate_name(value):
        return value == "" or (
            len(value) <= 100
            and bool(re.fullmatch(r"[A-Za-z .'-]*", value))
        )

    @staticmethod
    def validate_course(value):
        return value == "" or (
            len(value) <= 100
            and bool(re.fullmatch(r"[A-Za-z0-9 &().,'+/\-]*", value))
        )

    @staticmethod
    def validate_mobile(value):
        return value == "" or (value.isdigit() and len(value) <= 10)

    @staticmethod
    def validate_father_mobile(value):
        return value == "" or (value.isdigit() and len(value) <= 10)

    @staticmethod
    def validate_aadhar_no(value):
        return value == "" or (value.isdigit() and len(value) <= 12)

    @staticmethod
    def validate_session(value):
        return value == "" or (
            len(value) <= 7
            and bool(re.fullmatch(r"[0-9-]*", value))
        )

    @staticmethod
    def validate_email(value):
        return value == "" or (
            len(value) <= 100
            and bool(re.fullmatch(r"[A-Za-z0-9._%+@\-]*", value))
            and value.count("@") <= 1
        )

    @staticmethod
    def validate_address(value):
        return len(value) <= 255

    @staticmethod
    def validate_date_text(value):
        return value == "" or (
            len(value) <= 10
            and bool(re.fullmatch(r"[0-9\-]*", value))
        )

    @staticmethod
    def validate_search(value):
        return len(value) <= 100 and bool(
            re.fullmatch(r"[A-Za-z0-9 .,'&@+\-/]*", value)
        )

    @staticmethod
    def validate_id(value):
        return value == "" or (value.isdigit() and len(value) <= 20)

    # =========================================================
    # FORM HELPERS
    # =========================================================
    def _field_block(self, parent, field, row, col):
        block = tk.Frame(parent, bg=WHITE)
        block.grid(
            row=row,
            column=col,
            sticky="nsew",
            padx=5,
            pady=3 if getattr(self, "_compact_form", False) else 6,
        )
        return block

    def _label(self, parent, text):
        return tk.Label(
            parent,
            text=text,
            font=(FONT, 9, "bold"),
            bg=WHITE,
            fg=TEXT,
        )

    def _entry(self, parent, validator=None, width=20, readonly=False):
        kwargs = {
            "width": width,
            "font": (FONT, 10),
            "relief": "solid",
            "bd": 1,
            "bg": INPUT_BG,
            "fg": TEXT,
            "insertbackground": TEXT,
        }

        if validator:
            kwargs["validate"] = "key"
            kwargs["validatecommand"] = (
                parent.register(validator),
                "%P",
            )

        entry = tk.Entry(parent, **kwargs)

        if readonly:
            entry.configure(
                state="readonly",
                readonlybackground="#E9EEF5",
            )

        return entry

    def _help_label(self, parent, text=""):
        label = tk.Label(
            parent,
            text=text,
            font=(FONT, 8),
            bg=WHITE,
            fg=INFO,
            anchor="w",
            justify="left",
            wraplength=180,
        )
        label.pack(fill="x", pady=(3, 0))
        return label

    def _attach_validation_hint(self, entry, message_label, good_text):
        def focus_in(_event):
            if message_label.winfo_exists() and not message_label.cget("text"):
                message_label.config(
                    text="✓ " + good_text,
                    fg=INFO,
                )

        def focus_out(_event):
            if (
                message_label.winfo_exists()
                and message_label.cget("text").startswith("✓")
            ):
                message_label.config(text="")

        entry.bind("<FocusIn>", focus_in, add="+")
        entry.bind("<FocusOut>", focus_out, add="+")

    # =========================================================
    # PHOTO HELPERS
    # =========================================================
    def _photo_placeholder(self, parent, size=(120, 130)):
        frame = tk.Frame(
            parent,
            width=size[0],
            height=size[1],
            bg="#EAF1F8",
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        frame.pack_propagate(False)

        label = tk.Label(
            frame,
            text="STUDENT\nPHOTO",
            font=(FONT, 11, "bold"),
            bg="#EAF1F8",
            fg=MUTED,
            justify="center",
        )
        label.pack(expand=True)

        return frame, label

    def _load_photo_for_label(self, label, path, size=(115, 125)):
        if Image is None or ImageTk is None:
            label.configure(
                image="",
                text="Install Pillow\nfor photo preview",
                font=(FONT, 9, "bold"),
                bg="#EAF1F8",
                fg=MUTED,
            )
            return None

        if not path or not os.path.isfile(path):
            label.configure(
                image="",
                text="STUDENT\nPHOTO",
                font=(FONT, 11, "bold"),
                bg="#EAF1F8",
                fg=MUTED,
            )
            return None

        try:
            image = Image.open(path).convert("RGB")
            image = ImageOps.fit(image, size, method=Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            label.configure(image=photo, text="")
            label.image = photo
            return photo
        except Exception:
            label.configure(
                image="",
                text="PHOTO\nNOT FOUND",
                font=(FONT, 9, "bold"),
                bg="#EAF1F8",
                fg=MUTED,
            )
            label.image = None
            return None

    def choose_photo(self, path_var, preview_label, owner):
        file_path = filedialog.askopenfilename(
            parent=owner,
            title="Select Student Photo",
            filetypes=[
                ("Image Files", "*.jpg *.jpeg *.png *.bmp *.webp"),
                ("JPG Files", "*.jpg *.jpeg"),
                ("PNG Files", "*.png"),
                ("All Files", "*.*"),
            ],
        )

        if not file_path:
            return

        if Image is not None:
            try:
                with Image.open(file_path) as img:
                    img.verify()
            except Exception:
                messagebox.showwarning(
                    "Invalid Photo",
                    "Please select a valid image file.",
                    parent=owner,
                )
                return

        path_var.set(file_path)
        self._load_photo_for_label(preview_label, file_path)

    def choose_aadhar_photo(self, path_var, owner):
        """Choose and validate an Aadhar-card image without changing student photo."""
        file_path = filedialog.askopenfilename(
            parent=owner,
            title="Select Aadhar Photo",
            filetypes=[
                ("Image Files", "*.jpg *.jpeg *.png *.bmp *.webp"),
                ("JPG Files", "*.jpg *.jpeg"),
                ("PNG Files", "*.png"),
                ("All Files", "*.*"),
            ],
        )

        if not file_path:
            return

        extension = os.path.splitext(file_path)[1].lower()
        if extension not in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
            messagebox.showwarning(
                "Invalid Aadhar Photo",
                "Please select a JPG, JPEG, PNG, BMP or WEBP image.",
                parent=owner,
            )
            return

        if Image is not None:
            try:
                with Image.open(file_path) as img:
                    img.verify()
            except Exception:
                messagebox.showwarning(
                    "Invalid Aadhar Photo",
                    "The selected file is not a valid image.",
                    parent=owner,
                )
                return

        path_var.set(file_path)

    def _save_aadhar_photo(self, source_path, student_id):
        if not source_path or not os.path.isfile(source_path):
            return None

        extension = os.path.splitext(source_path)[1].lower()
        if extension not in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
            return None

        os.makedirs(PHOTO_DIR, exist_ok=True)
        self._delete_aadhar_photo_files(student_id)

        destination = os.path.join(
            PHOTO_DIR,
            f"aadhar_{student_id}{extension}",
        )

        try:
            shutil.copy2(source_path, destination)
            return os.path.relpath(
                destination,
                os.path.dirname(os.path.abspath(__file__)),
            )
        except Exception:
            return None

    def _delete_aadhar_photo_files(self, student_id):
        prefix = f"aadhar_{student_id}"
        try:
            for name in os.listdir(PHOTO_DIR):
                if (
                    os.path.splitext(name)[0] == prefix
                    and os.path.isfile(os.path.join(PHOTO_DIR, name))
                ):
                    try:
                        os.remove(os.path.join(PHOTO_DIR, name))
                    except OSError:
                        pass
        except OSError:
            pass

    def _save_photo(self, source_path, student_id):
        if not source_path:
            return None

        if not os.path.isfile(source_path):
            return None

        extension = os.path.splitext(source_path)[1].lower()
        if extension not in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
            return None

        destination = os.path.join(
            PHOTO_DIR,
            f"student_{student_id}{extension}",
        )

        # Remove old photo files for the same student.
        self._delete_student_photo_files(student_id)

        try:
            shutil.copy2(source_path, destination)
            return os.path.relpath(destination, os.path.dirname(os.path.abspath(__file__)))
        except Exception:
            return None

    def _absolute_photo_path(self, stored_path):
        if not stored_path:
            return ""

        if os.path.isabs(stored_path):
            return stored_path

        return os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            stored_path,
        )

    def _delete_student_photo_files(self, student_id):
        prefix = f"student_{student_id}"
        try:
            for name in os.listdir(PHOTO_DIR):
                if (
                    os.path.splitext(name)[0] == prefix
                    and os.path.isfile(os.path.join(PHOTO_DIR, name))
                ):
                    try:
                        os.remove(os.path.join(PHOTO_DIR, name))
                    except OSError:
                        pass
        except OSError:
            pass

    # =========================================================
    # STUDENT FORM
    # =========================================================
    def create_student_form(self, parent, include_id=True, photo_enabled=True, compact=False):
        old_compact = getattr(self, "_compact_form", False)
        self._compact_form = compact

        outer = tk.Frame(
            parent,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        outer.pack(fill="x", padx=18 if compact else 24, pady=8 if compact else 16)

        form = tk.LabelFrame(
            outer,
            text=" Student Information ",
            font=(FONT, 11, "bold"),
            bg=WHITE,
            fg=HEADER,
            bd=0,
            padx=8 if compact else 12,
            pady=6 if compact else 10,
        )
        form.pack(fill="both", expand=True)

        for col in range(5):
            form.grid_columnconfigure(col, weight=1, uniform="student_col")

        entries = {}

        # -----------------------------------------------------
        # Row 0
        # -----------------------------------------------------
        if include_id:
            block = self._field_block(form, "Student ID", 0, 0)
            self._label(block, "Student ID").pack(anchor="w")

            entry = self._entry(
                block,
                width=18,
                readonly=True,
            )
            entry.pack(fill="x", pady=(3 if compact else 5, 0))

            new_id = self.generate_student_id()
            if new_id is not None:
                entry.configure(state="normal")
                entry.insert(0, new_id)
                entry.configure(state="readonly")

            entries["Student ID"] = entry

        fields = [
            ("Name", 0, 1, self.validate_name, "Letters, spaces, . ' and - only"),
            ("Father Name", 0, 2, self.validate_name, "Letters, spaces, . ' and - only"),
            ("Mother Name", 0, 3, self.validate_name, "Letters, spaces, . ' and - only"),
        ]

        for field, row, col, validator, hint in fields:
            block = self._field_block(form, field, row, col)
            self._label(block, field).pack(anchor="w")

            entry = self._entry(
                block,
                validator=validator,
                width=19,
            )
            entry.pack(fill="x", pady=(3 if compact else 5, 0))

            msg = self._help_label(block)
            self._attach_validation_hint(entry, msg, hint)
            entries[field] = entry

        # DOB
        block = self._field_block(form, "DOB", 0, 4)
        self._label(block, "DOB").pack(anchor="w")

        date_frame = tk.Frame(block, bg=WHITE)
        date_frame.pack(fill="x", pady=(3 if compact else 5, 0))

        dob = self._entry(
            date_frame,
            validator=self.validate_date_text,
            width=12,
        )
        dob.pack(side="left", fill="x", expand=True)

        tk.Button(
            date_frame,
            text="▣",
            command=lambda e=dob, p=parent: self.open_calendar(
                e, "DOB", p
            ),
            font=(FONT, 9, "bold"),
            bg=PRIMARY,
            fg=WHITE,
            activebackground=PRIMARY_HOVER,
            relief="flat",
            bd=0,
            cursor="hand2",
            width=3,
        ).pack(side="left", padx=(4, 0))

        dob_msg = self._help_label(block)
        self._attach_validation_hint(
            dob,
            dob_msg,
            "Select date as DD-MM-YYYY",
        )
        entries["DOB"] = dob

        # -----------------------------------------------------
        # Row 1
        # -----------------------------------------------------
        block = self._field_block(form, "Admission Date", 1, 0)
        self._label(block, "Admission Date").pack(anchor="w")

        date_frame = tk.Frame(block, bg=WHITE)
        date_frame.pack(fill="x", pady=(3 if compact else 5, 0))

        admission = self._entry(
            date_frame,
            validator=self.validate_date_text,
            width=12,
        )
        admission.pack(side="left", fill="x", expand=True)

        tk.Button(
            date_frame,
            text="▣",
            command=lambda e=admission, p=parent: self.open_calendar(
                e, "Admission Date", p
            ),
            font=(FONT, 9, "bold"),
            bg=PRIMARY,
            fg=WHITE,
            activebackground=PRIMARY_HOVER,
            relief="flat",
            bd=0,
            cursor="hand2",
            width=3,
        ).pack(side="left", padx=(4, 0))

        adm_msg = self._help_label(block)
        self._attach_validation_hint(
            admission,
            adm_msg,
            "Select date as DD-MM-YYYY",
        )
        entries["Admission Date"] = admission

        # Gender
        block = self._field_block(form, "Gender", 1, 1)
        self._label(block, "Gender").pack(anchor="w")

        gender = ttk.Combobox(
            block,
            values=["Male", "Female", "Other"],
            state="readonly",
            style="Student.TCombobox",
            width=17,
        )
        gender.pack(fill="x", pady=(3 if compact else 5, 0))
        gender.set("")
        self._help_label(block, "Select Gender")
        entries["Gender"] = gender

        # Course
        block = self._field_block(form, "Course", 1, 2)
        self._label(block, "Course").pack(anchor="w")

        course = self._entry(
            block,
            validator=self.validate_course,
            width=19,
        )
        course.pack(fill="x", pady=(3 if compact else 5, 0))

        course_msg = self._help_label(block)
        self._attach_validation_hint(
            course,
            course_msg,
            "Letters, numbers and common course symbols",
        )
        entries["Course"] = course

        # Department
        block = self._field_block(form, "Department", 1, 3)
        self._label(block, "Department").pack(anchor="w")

        department = ttk.Combobox(
            block,
            values=[
                "Computer Science",
                "Information Technology",
                "Electronics Engineering",
                "Electrical Engineering",
                "Commerce",
                "Management",
                "English",
                "Mathematics",
                "Science",
                "Other",
            ],
            state="readonly",
            style="Student.TCombobox",
            width=17,
        )
        department.pack(fill="x", pady=(3 if compact else 5, 0))
        department.set("")
        self._help_label(block, "Select Department")
        entries["Department"] = department

        # Session
        block = self._field_block(form, "Session", 1, 4)
        self._label(block, "Session").pack(anchor="w")

        session = self._entry(
            block,
            validator=self.validate_session,
            width=17,
        )
        session.pack(fill="x", pady=(3 if compact else 5, 0))
        session_msg = self._help_label(block)
        self._attach_validation_hint(
            session,
            session_msg,
            "Enter session as YYYY-YY, e.g. 2026-27",
        )
        entries["Session"] = session

        # -----------------------------------------------------
        # Row 2
        # -----------------------------------------------------
        # Mobile
        block = self._field_block(form, "Mobile", 2, 0)
        self._label(block, "Mobile").pack(anchor="w")

        mobile = self._entry(
            block,
            validator=self.validate_mobile,
            width=19,
        )
        mobile.pack(fill="x", pady=(3 if compact else 5, 0))

        mobile_msg = self._help_label(block)
        self._attach_validation_hint(
            mobile,
            mobile_msg,
            "Exactly 10 digits, starting 6-9",
        )
        entries["Mobile"] = mobile

        # Father Mobile Number
        block = self._field_block(form, "Father Mobile", 2, 1)
        self._label(block, "Father Mobile Number").pack(anchor="w")

        father_mobile = self._entry(
            block,
            validator=self.validate_father_mobile,
            width=19,
        )
        father_mobile.pack(fill="x", pady=(3 if compact else 5, 0))

        father_mobile_msg = self._help_label(block)
        self._attach_validation_hint(
            father_mobile,
            father_mobile_msg,
            "Exactly 10 digits, starting 6-9",
        )
        entries["Father Mobile"] = father_mobile

        # Email
        block = self._field_block(form, "Email", 2, 2)
        self._label(block, "Email").pack(anchor="w")

        email = self._entry(
            block,
            validator=self.validate_email,
            width=19,
        )
        email.pack(fill="x", pady=(3 if compact else 5, 0))

        email_msg = self._help_label(block)
        self._attach_validation_hint(
            email,
            email_msg,
            "Example: student@gmail.com",
        )
        entries["Email"] = email

        # Aadhar Number
        block = self._field_block(form, "Aadhar No", 2, 4)
        self._label(block, "Aadhar No").pack(anchor="w")

        aadhar_no = self._entry(
            block,
            validator=self.validate_aadhar_no,
            width=19,
        )
        aadhar_no.pack(fill="x", pady=(3 if compact else 5, 0))

        aadhar_msg = self._help_label(block)
        self._attach_validation_hint(
            aadhar_no,
            aadhar_msg,
            "Exactly 12 digits",
        )
        entries["Aadhar No"] = aadhar_no

        # Address - placed on the next row so the form remains balanced.
        block = self._field_block(form, "Address", 3, 0)
        block.grid(columnspan=3, sticky="nsew")
        self._label(block, "Address").pack(anchor="w")

        address = self._entry(
            block,
            validator=self.validate_address,
            width=19,
        )
        address.pack(fill="x", pady=(3 if compact else 5, 0))

        address_msg = self._help_label(block)
        self._attach_validation_hint(
            address,
            address_msg,
            "Minimum 5 characters",
        )
        entries["Address"] = address

        # Aadhar Photo
        aadhar_photo_block = self._field_block(form, "Aadhar Photo", 3, 4)
        self._label(aadhar_photo_block, "Aadhar Photo").pack(anchor="w")

        aadhar_photo_var = tk.StringVar()
        aadhar_photo_row = tk.Frame(aadhar_photo_block, bg=WHITE)
        aadhar_photo_row.pack(fill="x", pady=(3 if compact else 5, 0))

        aadhar_photo_name = tk.Entry(
            aadhar_photo_row,
            textvariable=aadhar_photo_var,
            font=(FONT, 9),
            relief="solid",
            bd=1,
            bg=INPUT_BG,
            fg=TEXT,
            state="readonly",
        )
        aadhar_photo_name.pack(side="left", fill="x", expand=True)

        self._button(
            aadhar_photo_row,
            "CHOOSE",
            lambda v=aadhar_photo_var, p=parent: self.choose_aadhar_photo(v, p),
            PRIMARY,
            9,
            1,
        ).pack(side="left", padx=(4, 0))

        aadhar_photo_msg = self._help_label(aadhar_photo_block)
        aadhar_photo_msg.config(text="JPG / PNG / JPEG (optional)")
        entries["Aadhar Photo"] = aadhar_photo_var


        # -----------------------------------------------------
        # PHOTO
        # -----------------------------------------------------
        if photo_enabled:
            photo_block = tk.Frame(form, bg=WHITE)
            photo_block.grid(
                row=2,
                column=3,
                rowspan=2,
                sticky="nsew",
                padx=8,
                pady=4 if compact else 7,
            )

            tk.Label(
                photo_block,
                text="Student Photo",
                font=(FONT, 9, "bold"),
                bg=WHITE,
                fg=TEXT,
            ).pack(anchor="w")

            preview_frame = tk.Frame(
                photo_block,
                bg="#EAF1F8",
                width=105 if compact else 115,
                height=115 if compact else 125,
                highlightbackground=BORDER,
                highlightthickness=1,
            )
            preview_frame.pack(pady=(3 if compact else 5, 5 if compact else 6))
            preview_frame.pack_propagate(False)

            preview_label = tk.Label(
                preview_frame,
                text="STUDENT\nPHOTO",
                font=(FONT, 10, "bold"),
                bg="#EAF1F8",
                fg=MUTED,
                justify="center",
            )
            preview_label.pack(expand=True)

            photo_var = tk.StringVar()

            choose = self._button(
                photo_block,
                "CHOOSE PHOTO",
                lambda v=photo_var, l=preview_label, p=parent:
                    self.choose_photo(v, l, p),
                PRIMARY,
                width=15,
                height=1,
            )
            choose.pack(pady=(0, 3 if compact else 4))

            tk.Label(
                photo_block,
                text="JPG / PNG / JPEG",
                font=(FONT, 8),
                bg=WHITE,
                fg=MUTED,
            ).pack()

            entries["Photo"] = photo_var
            entries["Photo Preview"] = preview_label

        self._compact_form = old_compact
        return entries

    # =========================================================
    # CALENDAR
    # =========================================================
    def open_calendar(self, entry, field, parent):
        if Calendar is None:
            messagebox.showerror(
                "Calendar Not Available",
                "tkcalendar is not installed.\n\n"
                "Run:\n"
                "pip install tkcalendar",
                parent=parent,
            )
            return

        calendar_window = tk.Toplevel(parent)
        calendar_window.title(field)
        calendar_window.configure(bg=WHITE)
        calendar_window.resizable(False, False)
        calendar_window.transient(parent)

        # Open the calendar directly BELOW the clicked date entry.
        # This keeps the Add Student window in place and prevents the
        # calendar from appearing at the top-left of the screen.
        try:
            parent.update_idletasks()
            entry.update_idletasks()
            popup_x = entry.winfo_rootx()
            popup_y = entry.winfo_rooty() + entry.winfo_height() + 4
        except tk.TclError:
            popup_x = parent.winfo_rootx() + 20
            popup_y = parent.winfo_rooty() + parent.winfo_height() // 2

        # Build the calendar first so its actual size is known.

        selected = date.today()

        try:
            if entry.get().strip():
                selected = datetime.strptime(
                    entry.get().strip(),
                    "%d-%m-%Y",
                ).date()
        except ValueError:
            pass

        tk.Label(
            calendar_window,
            text="SELECT " + field.upper(),
            font=(FONT, 11, "bold"),
            bg=HEADER,
            fg=WHITE,
            padx=18,
            pady=10,
        ).pack(fill="x")

        calendar = Calendar(
            calendar_window,
            selectmode="day",
            year=selected.year,
            month=selected.month,
            day=selected.day,
            date_pattern="dd-mm-yyyy",
            font=(FONT, 10),
            background=PRIMARY,
            foreground=WHITE,
            headersbackground=HEADER,
            headersforeground=WHITE,
            selectbackground=SUCCESS,
            selectforeground=WHITE,
        )
        calendar.pack(padx=12, pady=12)

        buttons = tk.Frame(calendar_window, bg=WHITE)
        buttons.pack(pady=(0, 12))

        def select_date():
            entry.delete(0, tk.END)
            entry.insert(0, calendar.get_date())
            self.close_calendar(calendar_window)

            # Keep the Add/Update window visible and active.
            try:
                parent.deiconify()
                parent.lift()
                parent.focus_force()
                entry.focus_set()
            except tk.TclError:
                pass

        self._button(
            buttons,
            "SELECT DATE",
            select_date,
            SUCCESS,
            14,
            1,
        ).pack(side="left", padx=5)

        self._button(
            buttons,
            "CANCEL",
            lambda: self.close_calendar(calendar_window),
            SECONDARY,
            11,
            1,
        ).pack(side="left", padx=5)

        # Calculate popup size and place it under the clicked entry.
        calendar_window.update_idletasks()
        popup_w = calendar_window.winfo_width()
        popup_h = calendar_window.winfo_height()
        screen_w = calendar_window.winfo_screenwidth()
        screen_h = calendar_window.winfo_screenheight()

        # Keep the popup on-screen while preserving the preferred
        # position immediately below the date field whenever possible.
        if popup_x + popup_w > screen_w - 8:
            popup_x = screen_w - popup_w - 8
        if popup_x < 8:
            popup_x = 8

        if popup_y + popup_h > screen_h - 8:
            # If there is not enough room below, place it above the entry.
            popup_y = entry.winfo_rooty() - popup_h - 4
        if popup_y < 8:
            popup_y = 8

        calendar_window.geometry(f"{popup_w}x{popup_h}+{popup_x}+{popup_y}")
        calendar_window.lift()
        calendar_window.grab_set()

    def close_calendar(self, window):
        try:
            window.grab_release()
        except tk.TclError:
            pass

        try:
            window.destroy()
        except tk.TclError:
            pass

    # =========================================================
    # DATE / FORM VALUES
    # =========================================================
    @staticmethod
    def convert_date_for_mysql(value):
        if not value:
            return None

        try:
            return datetime.strptime(
                value.strip(),
                "%d-%m-%Y",
            ).strftime("%Y-%m-%d")
        except ValueError:
            return False

    @staticmethod
    def format_db_date(value):
        if value is None:
            return ""

        if hasattr(value, "strftime"):
            return value.strftime("%d-%m-%Y")

        try:
            return datetime.strptime(
                str(value),
                "%Y-%m-%d",
            ).strftime("%d-%m-%Y")
        except ValueError:
            return str(value)

    def _get_values(self, entries):
        values = {}

        for field, widget in entries.items():
            if field == "Photo Preview":
                continue

            try:
                if isinstance(widget, tk.StringVar):
                    values[field] = widget.get().strip()
                else:
                    values[field] = widget.get().strip()
            except (tk.TclError, AttributeError):
                values[field] = ""

        return values

    def _validation_error(self, entries, owner, field, message):
        messagebox.showwarning(
            "Invalid Entry",
            message,
            parent=owner,
        )

        if field in entries:
            try:
                entries[field].focus_set()
            except tk.TclError:
                pass

        return None

    def validate_complete_form(self, entries, owner):
        values = self._get_values(entries)

        if "Student ID" in entries and not values.get("Student ID"):
            return self._validation_error(
                entries,
                owner,
                "Student ID",
                "Student ID could not be generated.",
            )

        if not values.get("Name"):
            return self._validation_error(
                entries,
                owner,
                "Name",
                "Please fill out Student Name.",
            )

        if not re.fullmatch(
            r"[A-Za-z .'-]{1,100}",
            values["Name"],
        ):
            return self._validation_error(
                entries,
                owner,
                "Name",
                "Name: only letters, spaces, dot, apostrophe and hyphen are allowed.",
            )

        for field in ("Father Name", "Mother Name"):
            if values[field] and not re.fullmatch(
                r"[A-Za-z .'-]{1,100}",
                values[field],
            ):
                return self._validation_error(
                    entries,
                    owner,
                    field,
                    f"{field}: only letters, spaces, dot, apostrophe and hyphen are allowed.",
                )

        if not values["DOB"]:
            return self._validation_error(
                entries,
                owner,
                "DOB",
                "Please select DOB from the calendar.",
            )

        dob = self.convert_date_for_mysql(values["DOB"])
        if dob is False:
            return self._validation_error(
                entries,
                owner,
                "DOB",
                "Invalid DOB. Please select a valid calendar date.",
            )

        if not values["Admission Date"]:
            return self._validation_error(
                entries,
                owner,
                "Admission Date",
                "Please select Admission Date from the calendar.",
            )

        admission = self.convert_date_for_mysql(
            values["Admission Date"]
        )
        if admission is False:
            return self._validation_error(
                entries,
                owner,
                "Admission Date",
                "Invalid Admission Date. Please select a valid calendar date.",
            )

        dob_date = datetime.strptime(
            values["DOB"],
            "%d-%m-%Y",
        ).date()

        admission_date = datetime.strptime(
            values["Admission Date"],
            "%d-%m-%Y",
        ).date()

        today = date.today()

        if dob_date > today:
            return self._validation_error(
                entries,
                owner,
                "DOB",
                "DOB cannot be a future date.",
            )

        if admission_date > today:
            return self._validation_error(
                entries,
                owner,
                "Admission Date",
                "Admission Date cannot be a future date.",
            )

        if admission_date < dob_date:
            return self._validation_error(
                entries,
                owner,
                "Admission Date",
                "Admission Date cannot be earlier than DOB.",
            )

        if values["Gender"] not in ("Male", "Female", "Other"):
            return self._validation_error(
                entries,
                owner,
                "Gender",
                "Please select Gender.",
            )

        if not values["Course"]:
            return self._validation_error(
                entries,
                owner,
                "Course",
                "Please enter Course.",
            )

        if not re.fullmatch(
            r"[A-Za-z0-9 &().,'+/\-]{1,100}",
            values["Course"],
        ):
            return self._validation_error(
                entries,
                owner,
                "Course",
                "Course contains invalid characters.",
            )

        departments = {
            "Computer Science",
            "Information Technology",
            "Electronics Engineering",
            "Electrical Engineering",
            "Commerce",
            "Management",
            "English",
            "Mathematics",
            "Science",
            "Other",
        }

        if values["Department"] not in departments:
            return self._validation_error(
                entries,
                owner,
                "Department",
                "Please select Department.",
            )

        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}", values["Session"]):
            return self._validation_error(
                entries,
                owner,
                "Session",
                "Session must be entered in YYYY-YY format, e.g. 2026-27.",
            )

        if not re.fullmatch(
            r"[6-9][0-9]{9}",
            values["Mobile"],
        ):
            return self._validation_error(
                entries,
                owner,
                "Mobile",
                "Mobile must be exactly 10 digits and start with 6, 7, 8 or 9.",
            )

        if values.get("Father Mobile") and not re.fullmatch(
            r"[6-9][0-9]{9}",
            values["Father Mobile"],
        ):
            return self._validation_error(
                entries,
                owner,
                "Father Mobile",
                "Father Mobile Number must be exactly 10 digits and start with 6, 7, 8 or 9.",
            )

        if values.get("Aadhar No") and not re.fullmatch(
            r"[0-9]{12}",
            values["Aadhar No"],
        ):
            return self._validation_error(
                entries,
                owner,
                "Aadhar No",
                "Aadhar No must be exactly 12 digits.",
            )

        if values.get("Aadhar Photo"):
            aadhar_path = values["Aadhar Photo"]
            extension = os.path.splitext(aadhar_path)[1].lower()
            if (
                not os.path.isfile(aadhar_path)
                or extension not in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
            ):
                return self._validation_error(
                    entries,
                    owner,
                    "Aadhar Photo",
                    "Please select a valid Aadhar image (JPG, JPEG, PNG, BMP or WEBP).",
                )

        if not re.fullmatch(
            r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            values["Email"],
        ):
            return self._validation_error(
                entries,
                owner,
                "Email",
                "Please enter a valid email address.",
            )

        if not values["Address"]:
            return self._validation_error(
                entries,
                owner,
                "Address",
                "Please fill out Address.",
            )

        if len(values["Address"]) < 5:
            return self._validation_error(
                entries,
                owner,
                "Address",
                "Please enter a complete address (minimum 5 characters).",
            )

        values["DOB"] = dob
        values["Admission Date"] = admission
        return values

    # =========================================================
    # ADD STUDENT
    # =========================================================
    def open_add_window(self):
        win = tk.Toplevel(self.window)
        win.title("Add Student")
        win.configure(bg=BG)

        # Use the normal Windows title bar so the standard
        # Minimize (-), Maximize/Restore (□) and Close (X)
        # buttons are visible.  Do NOT use overrideredirect(True).
        win.overrideredirect(False)
        win.resizable(True, True)
        try:
            win.wm_attributes("-toolwindow", False)
        except tk.TclError:
            pass

        win.geometry("1180x680")
        win.minsize(1050, 640)

        # Keep this as a normal independent child window.
        # Using transient() can make Windows treat it like a dialog
        # and may hide the Minimize/Maximize controls.

        self._make_header(
            win,
            "ADD STUDENT",
            "Enter student information and select a student photo",
        )

        entries = self.create_student_form(
            win,
            include_id=True,
            photo_enabled=True,
        )

        status = tk.Label(
            win,
            text="✓ Student ID is generated automatically. "
                 "Fill all required fields.",
            font=(FONT, 9, "bold"),
            bg=BG,
            fg=INFO,
            anchor="w",
        )
        status.pack(fill="x", padx=30, pady=(0, 4))

        buttons = tk.Frame(win, bg=BG)
        buttons.pack(pady=6)

        self._button(
            buttons,
            "ADD STUDENT",
            lambda: self.add_student(entries, win),
            SUCCESS,
            18,
            1,
        ).pack(side="left", padx=6)

        self._button(
            buttons,
            "CLEAR",
            lambda: self.clear_form(entries, True),
            SECONDARY,
            14,
            1,
        ).pack(side="left", padx=6)

        self._button(
            buttons,
            "CLOSE",
            win.destroy,
            DANGER,
            12,
            1,
        ).pack(side="left", padx=6)

        win.protocol("WM_DELETE_WINDOW", win.destroy)

        entries["Name"].focus_set()

    def add_student(self, entries, owner):
        values = self.validate_complete_form(
            entries,
            owner,
        )

        if values is None:
            return

        if not self.ensure_student_table():
            return

        new_id = self.generate_student_id()
        if new_id is None:
            return

        values["Student ID"] = new_id

        photo_stored_path = None
        source_photo = values.get("Photo", "")

        if source_photo:
            photo_stored_path = self._save_photo(
                source_photo,
                new_id,
            )

            if not photo_stored_path:
                messagebox.showwarning(
                    "Photo",
                    "Student photo could not be saved. "
                    "The student can still be added without a photo.",
                    parent=owner,
                )

        aadhar_photo_stored_path = None
        source_aadhar_photo = values.get("Aadhar Photo", "")

        if source_aadhar_photo:
            aadhar_photo_stored_path = self._save_aadhar_photo(
                source_aadhar_photo,
                new_id,
            )

            if not aadhar_photo_stored_path:
                messagebox.showwarning(
                    "Aadhar Photo",
                    "Aadhar photo could not be saved. "
                    "The student can still be added without it.",
                    parent=owner,
                )

        connection = get_connection()
        if connection is None:
            return

        cursor = None

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                INSERT INTO students
                (
                    student_id, name, father_name, mother_name,
                    dob, admission_date, gender, course,
                    department, session, mobile, father_mobile,
                    aadhar_no, email, address, photo, aadhar_photo
                )
                VALUES
                (
                    %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s,
                    %s
                )
                """,
                (
                    new_id,
                    values["Name"],
                    values["Father Name"] or None,
                    values["Mother Name"] or None,
                    values["DOB"],
                    values["Admission Date"],
                    values["Gender"],
                    values["Course"],
                    values["Department"],
                    values["Session"],
                    values["Mobile"],
                    values["Father Mobile"] or None,
                    values["Aadhar No"] or None,
                    values["Email"],
                    values["Address"],
                    photo_stored_path,
                    aadhar_photo_stored_path,
                ),
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                f"Student added successfully.\n"
                f"Student ID: {new_id}",
                parent=owner,
            )

            self.clear_form(entries, True)

        except Exception as exc:
            try:
                connection.rollback()
            except Exception:
                pass

            if photo_stored_path:
                self._delete_student_photo_files(new_id)
            if aadhar_photo_stored_path:
                self._delete_aadhar_photo_files(new_id)

            messagebox.showerror(
                "Database Error",
                str(exc),
                parent=owner,
            )

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # =========================================================
    # UPDATE STUDENT
    # =========================================================
    def open_update_window(self):
        """Open a compact, responsive Update Student window with page and table scrolling."""
        win = tk.Toplevel(self.window)
        win.title("Update Student")
        win.configure(bg=BG)

        # Normal Windows title bar: Minimize / Maximize / Restore / Close.
        win.overrideredirect(False)
        win.resizable(True, True)

        try:
            win.wm_attributes("-toolwindow", False)
        except tk.TclError:
            pass

        # Compact default size; the page itself can be scrolled on smaller screens.
        win.geometry("1120x650")
        win.minsize(850, 520)

        self._make_header(
            win,
            "UPDATE STUDENT",
            "Search a student, select the record, edit details and update",
        )

        # =========================================================
        # RESPONSIVE WEBSITE-STYLE PAGE SCROLL
        # =========================================================
        scroll_container = tk.Frame(win, bg=BG)
        scroll_container.pack(fill="both", expand=True)

        canvas = tk.Canvas(
            scroll_container,
            bg=BG,
            highlightthickness=0,
            bd=0,
        )

        vbar = ttk.Scrollbar(
            scroll_container,
            orient="vertical",
            command=canvas.yview,
        )
        hbar = ttk.Scrollbar(
            win,
            orient="horizontal",
            command=canvas.xview,
        )

        canvas.configure(
            yscrollcommand=vbar.set,
            xscrollcommand=hbar.set,
        )

        canvas.pack(side="left", fill="both", expand=True)
        vbar.pack(side="right", fill="y")
        hbar.pack(side="bottom", fill="x")

        content = tk.Frame(canvas, bg=BG)
        content_window = canvas.create_window(
            (0, 0),
            window=content,
            anchor="nw",
            width=1100,
        )

        MIN_CONTENT_WIDTH = 1100

        def update_scroll_region(_event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def fit_content_width(event):
            # Keep the form readable. When the window becomes narrower,
            # the page gets a horizontal scrollbar instead of cutting fields.
            canvas.itemconfigure(
                content_window,
                width=max(event.width, MIN_CONTENT_WIDTH),
            )
            update_scroll_region()

        content.bind("<Configure>", update_scroll_region)
        canvas.bind("<Configure>", fit_content_width)

        # The binding is placed on THIS toplevel, not bind_all().
        # Therefore closing this window cannot remove mouse-wheel
        # bindings belonging to other application windows.
        def page_mousewheel(event):
            try:
                widget = event.widget

                # Treeview handles its own scrolling.
                if widget == table or str(widget).startswith(str(table) + "."):
                    return

                if event.state & 0x0001:  # Shift + wheel = horizontal page scroll
                    canvas.xview_scroll(
                        -int(event.delta / 120),
                        "units",
                    )
                else:
                    canvas.yview_scroll(
                        -int(event.delta / 120),
                        "units",
                    )
            except (tk.TclError, AttributeError):
                pass

        win.bind("<MouseWheel>", page_mousewheel, add="+")
        win.bind("<Shift-MouseWheel>", page_mousewheel, add="+")

        def cleanup():
            try:
                win.unbind("<MouseWheel>")
                win.unbind("<Shift-MouseWheel>")
            except tk.TclError:
                pass

            try:
                win.destroy()
            except tk.TclError:
                pass

        win.protocol("WM_DELETE_WINDOW", cleanup)

        # =========================================================
        # COMPACT STUDENT FORM
        # =========================================================
        entries = self.create_student_form(
            content,
            include_id=True,
            photo_enabled=True,
            compact=True,
        )

        current_photo = {"path": ""}

        # =========================================================
        # SEARCH + ACTION BAR
        # Kept immediately below the compact form to remove
        # unnecessary empty space.
        # =========================================================
        search_card = tk.Frame(
            content,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        search_card.pack(
            fill="x",
            padx=18,
            pady=(0, 6),
        )

        search_row = tk.Frame(search_card, bg=WHITE)
        search_row.pack(
            fill="x",
            padx=8,
            pady=5,
        )

        tk.Label(
            search_row,
            text="SEARCH STUDENT",
            font=(FONT, 9, "bold"),
            bg=WHITE,
            fg=HEADER,
        ).pack(
            side="left",
            padx=(0, 4),
        )

        vcmd = (
            win.register(self.validate_search),
            "%P",
        )

        search_entry = tk.Entry(
            search_row,
            width=20,
            font=(FONT, 10),
            relief="solid",
            bd=1,
            validate="key",
            validatecommand=vcmd,
        )
        search_entry.pack(
            side="left",
            padx=(0, 4),
            ipady=2,
        )

        # Create the table BEFORE the callbacks that reference it.
        table = self.create_table(
            content,
            height=6,
            fixed_height=300,
        )

        def perform_search():
            self._load_search_results(
                table,
                search_entry.get().strip(),
                win,
            )

        def show_all():
            search_entry.delete(0, tk.END)
            self.load_students(table)

        self._button(
            search_row,
            "SEARCH",
            perform_search,
            PRIMARY,
            10,
            1,
        ).pack(side="left", padx=2)

        self._button(
            search_row,
            "SHOW ALL",
            show_all,
            SECONDARY,
            10,
            1,
        ).pack(side="left", padx=2)

        self._button(
            search_row,
            "UPDATE",
            lambda: self.update_student(
                entries,
                win,
                table,
                current_photo,
            ),
            PRIMARY,
            10,
            1,
        ).pack(side="left", padx=2)

        self._button(
            search_row,
            "CLEAR",
            lambda: self.clear_form(entries, False),
            SECONDARY,
            10,
            1,
        ).pack(side="left", padx=2)

        self.load_students(table)

        # =========================================================
        # SELECT TABLE RECORD
        # =========================================================
        def select_row(_event=None):
            selected = table.focus()
            if not selected:
                return

            row = table.item(selected, "values")

            fields = [
                "Student ID",
                "Name",
                "Father Name",
                "Mother Name",
                "DOB",
                "Admission Date",
                "Gender",
                "Course",
                "Department",
                "Session",
                "Mobile",
                "Father Mobile",
                "Aadhar No",
                "Email",
                "Address",
            ]

            for index, field in enumerate(fields):
                if index >= len(row):
                    break

                widget = entries.get(field)
                if widget is None:
                    continue

                value = row[index]

                if isinstance(widget, ttk.Combobox):
                    widget.set(value)
                else:
                    if field == "Student ID":
                        widget.configure(state="normal")

                    widget.delete(0, tk.END)
                    widget.insert(0, value)

                    if field == "Student ID":
                        widget.configure(state="readonly")

            path = self.table_photo_paths.get(selected, "")
            current_photo["path"] = path

            # Load the three additional stored fields from MySQL.
            try:
                connection = get_connection()
                if connection is not None:
                    cursor = connection.cursor()
                    cursor.execute(
                        """
                        SELECT father_mobile, aadhar_no, aadhar_photo
                        FROM students
                        WHERE student_id=%s
                        """,
                        (row[0],),
                    )
                    extra = cursor.fetchone()
                    cursor.close()
                    connection.close()

                    if extra:
                        if "Father Mobile" in entries:
                            entries["Father Mobile"].delete(0, tk.END)
                            entries["Father Mobile"].insert(0, extra[0] or "")
                        if "Aadhar No" in entries:
                            entries["Aadhar No"].delete(0, tk.END)
                            entries["Aadhar No"].insert(0, extra[1] or "")
                        if "Aadhar Photo" in entries:
                            entries["Aadhar Photo"].set(extra[2] or "")
            except Exception:
                pass

            if "Photo" in entries:
                try:
                    entries["Photo"].set(path)
                except tk.TclError:
                    pass

            if "Photo Preview" in entries:
                self._load_photo_for_label(
                    entries["Photo Preview"],
                    self._absolute_photo_path(path),
                )

            search_entry.delete(0, tk.END)
            search_entry.insert(0, row[0])

        table.bind("<ButtonRelease-1>", select_row)
        table.bind("<Double-1>", select_row)

        # =========================================================
        # TABLE MOUSE WHEEL
        # =========================================================
        def table_mousewheel(event):
            try:
                table.yview_scroll(
                    -int(event.delta / 120),
                    "units",
                )
            except tk.TclError:
                pass
            return "break"

        def table_shift_mousewheel(event):
            try:
                table.xview_scroll(
                    -int(event.delta / 120),
                    "units",
                )
            except tk.TclError:
                pass
            return "break"

        table.bind("<MouseWheel>", table_mousewheel)
        table.bind("<Shift-MouseWheel>", table_shift_mousewheel)

        search_entry.bind(
            "<Return>",
            lambda _event: perform_search(),
        )
        search_entry.focus_set()

        # Make sure the initial scroll region is correct.
        win.update_idletasks()
        update_scroll_region()

    def update_student(
        self,
        entries,
        owner,
        table,
        current_photo=None,
    ):
        values = self.validate_complete_form(
            entries,
            owner,
        )

        if values is None:
            return

        student_id = values.get("Student ID", "")

        if not student_id:
            messagebox.showwarning(
                "Update",
                "Please search and select a student from the table first.",
                parent=owner,
            )
            return

        if not self.ensure_student_table():
            return

        old_photo = ""
        if current_photo:
            old_photo = current_photo.get("path", "")

        old_aadhar_photo = ""
        lookup_connection = get_connection()
        if lookup_connection is not None:
            lookup_cursor = None
            try:
                lookup_cursor = lookup_connection.cursor()
                lookup_cursor.execute(
                    "SELECT aadhar_photo FROM students WHERE student_id=%s",
                    (student_id,),
                )
                lookup_result = lookup_cursor.fetchone()
                if lookup_result:
                    old_aadhar_photo = lookup_result[0] or ""
            except Exception:
                old_aadhar_photo = ""
            finally:
                if lookup_cursor:
                    lookup_cursor.close()
                lookup_connection.close()

        selected_photo_source = values.get("Photo", "")
        new_photo = old_photo

        # If the user selected a new photo, save it.
        if selected_photo_source and (
            os.path.abspath(selected_photo_source)
            != os.path.abspath(self._absolute_photo_path(old_photo))
            if old_photo
            else True
        ):
            saved = self._save_photo(
                selected_photo_source,
                student_id,
            )

            if saved:
                new_photo = saved
            else:
                messagebox.showwarning(
                    "Photo",
                    "New photo could not be saved. "
                    "The existing photo will be kept.",
                    parent=owner,
                )

        selected_aadhar_source = values.get("Aadhar Photo", "")
        new_aadhar_photo = old_aadhar_photo

        if selected_aadhar_source and (
            os.path.abspath(selected_aadhar_source)
            != os.path.abspath(self._absolute_photo_path(old_aadhar_photo))
            if old_aadhar_photo
            else True
        ):
            saved_aadhar = self._save_aadhar_photo(
                selected_aadhar_source,
                student_id,
            )
            if saved_aadhar:
                new_aadhar_photo = saved_aadhar
            else:
                messagebox.showwarning(
                    "Aadhar Photo",
                    "New Aadhar photo could not be saved. "
                    "The existing Aadhar photo will be kept.",
                    parent=owner,
                )

        connection = get_connection()
        if connection is None:
            return

        cursor = None

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                UPDATE students SET
                    name=%s,
                    father_name=%s,
                    mother_name=%s,
                    dob=%s,
                    admission_date=%s,
                    gender=%s,
                    course=%s,
                    department=%s,
                    session=%s,
                    mobile=%s,
                    father_mobile=%s,
                    aadhar_no=%s,
                    email=%s,
                    address=%s,
                    photo=%s,
                    aadhar_photo=%s
                WHERE student_id=%s
                """,
                (
                    values["Name"],
                    values["Father Name"] or None,
                    values["Mother Name"] or None,
                    values["DOB"],
                    values["Admission Date"],
                    values["Gender"],
                    values["Course"],
                    values["Department"],
                    values["Session"],
                    values["Mobile"],
                    values["Father Mobile"] or None,
                    values["Aadhar No"] or None,
                    values["Email"],
                    values["Address"],
                    new_photo,
                    new_aadhar_photo,
                    student_id,
                ),
            )

            connection.commit()

            if cursor.rowcount == 0:
                messagebox.showwarning(
                    "Not Found",
                    "Student ID was not found.",
                    parent=owner,
                )
                return

            if current_photo:
                current_photo["path"] = new_photo

            messagebox.showinfo(
                "Success",
                "Student updated successfully.",
                parent=owner,
            )

            self.load_students(table)

        except Exception as exc:
            try:
                connection.rollback()
            except Exception:
                pass

            messagebox.showerror(
                "Database Error",
                str(exc),
                parent=owner,
            )

        finally:
            if cursor:
                cursor.close()
            connection.close()

    # =========================================================
    # SEARCH
    # =========================================================
    def open_search_window(self):
        win = tk.Toplevel(self.window)
        win.title("Search Student")
        win.configure(bg=BG)
         # Use the normal Windows title bar so the standard
        # Minimize (-), Maximize/Restore (□) and Close (X)
        # buttons are visible.  Do NOT use overrideredirect(True).
        win.overrideredirect(False)
        win.resizable(True, True)
        try:
            win.wm_attributes("-toolwindow", False)
        except tk.TclError:
            pass

        win.geometry("1180x680")
        win.minsize(1050, 640)

        # Keep this as a normal independent child window.
        # Using transient() can make Windows treat it like a dialog
        # and may hide the Minimize/Maximize controls.

        self._make_header(
            win,
            "SEARCH STUDENT",
            "Search by Student ID or Student Name",
        )

        search_frame = tk.Frame(win, bg=BG)
        search_frame.pack(
            fill="x",
            padx=30,
            pady=18,
        )

        tk.Label(
            search_frame,
            text="Student ID / Name",
            font=(FONT, 10, "bold"),
            bg=BG,
            fg=TEXT,
        ).pack(side="left", padx=(0, 8))

        vcmd = (
            win.register(self.validate_search),
            "%P",
        )

        entry = tk.Entry(
            search_frame,
            width=30,
            font=(FONT, 10),
            relief="solid",
            bd=1,
            validate="key",
            validatecommand=vcmd,
        )
        entry.pack(
            side="left",
            padx=5,
            ipady=5,
        )

        table = self.create_table(win)

        def search():
            text = entry.get().strip()
            self._load_search_results(
                table,
                text,
                win,
            )

        self._button(
            search_frame,
            "SEARCH",
            search,
            PRIMARY,
            12,
            1,
        ).pack(side="left", padx=5)

        self._button(
            search_frame,
            "SHOW ALL",
            lambda: self.load_students(table),
            SECONDARY,
            12,
            1,
        ).pack(side="left", padx=5)

        entry.bind(
            "<Return>",
            lambda _event: search(),
        )

        entry.focus_set()
        self.load_students(table)

        # Double-click any record to view BOTH Student Photo and Aadhar Photo.
        table.bind(
            "<Double-1>",
            lambda _event: self.open_both_photos_from_table(table),
        )

        def photo_column_click(event):
            column = table.identify_column(event.x)
            if column in ("#0", "#16"):
                self.open_both_photos_from_table(table)
                return "break"

        table.bind("<ButtonRelease-1>", photo_column_click, add="+")

    def _load_search_results(self, table, text, owner):
        for item in table.get_children():
            table.delete(item)

        self.table_photo_paths = {}
        self.table_aadhar_paths = {}
        self.table_images = {}

        if not self.ensure_student_table():
            return

        connection = get_connection()
        if connection is None:
            return

        cursor = None

        try:
            cursor = connection.cursor()

            pattern = "%" + text + "%"

            cursor.execute(
                """
                SELECT
                    student_id, name, father_name, mother_name,
                    dob, admission_date, gender, course,
                    department, session, mobile, father_mobile,
                    aadhar_no, email, address, photo, aadhar_photo
                FROM students
                WHERE student_id LIKE %s
                   OR name LIKE %s
                ORDER BY CAST(student_id AS UNSIGNED), student_id
                """,
                (pattern, pattern),
            )

            rows = cursor.fetchall()

            for row in rows:
                self.insert_table_row(
                    table,
                    row,
                )

            if not rows:
                messagebox.showinfo(
                    "Search",
                    "No student found.",
                    parent=owner,
                )

        except Exception as exc:
            messagebox.showerror(
                "Search Error",
                str(exc),
                parent=owner,
            )

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def open_aadhar_photo_from_table(self, table):
        """Open the selected student's saved Aadhar photo in a preview window."""
        selected = table.focus()
        if not selected:
            messagebox.showinfo(
                "Aadhar Photo",
                "Please select a student record first.",
                parent=table.winfo_toplevel(),
            )
            return

        path = getattr(self, "table_aadhar_paths", {}).get(selected, "")
        absolute_path = self._absolute_photo_path(path)

        if not path or not os.path.isfile(absolute_path):
            messagebox.showinfo(
                "Aadhar Photo",
                "Aadhar photo is not available for this student.",
                parent=table.winfo_toplevel(),
            )
            return

        if Image is None or ImageTk is None:
            try:
                os.startfile(absolute_path)
            except Exception as exc:
                messagebox.showerror(
                    "Aadhar Photo",
                    str(exc),
                    parent=table.winfo_toplevel(),
                )
            return

        preview = tk.Toplevel(table.winfo_toplevel())
        preview.title("Aadhar Photo")
        preview.configure(bg=BG)
        preview.resizable(True, True)
        preview.geometry("620x430")
        preview.minsize(420, 300)

        try:
            image = Image.open(absolute_path).convert("RGB")
            image.thumbnail((560, 340), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)

            label = tk.Label(
                preview,
                image=photo,
                bg=BG,
            )
            label.image = photo
            label.pack(fill="both", expand=True, padx=20, pady=20)

            tk.Label(
                preview,
                text="Aadhar Photo",
                font=(FONT, 10, "bold"),
                bg=BG,
                fg=TEXT,
            ).pack(pady=(0, 12))

        except Exception as exc:
            preview.destroy()
            messagebox.showerror(
                "Aadhar Photo",
                f"Could not open Aadhar photo.\n{exc}",
                parent=table.winfo_toplevel(),
            )

    def open_both_photos_from_table(self, table):
        """Show the selected student's Student Photo and Aadhar Photo together."""
        selected = table.focus()
        owner = table.winfo_toplevel()

        if not selected:
            messagebox.showinfo(
                "Student Photos",
                "Please select a student record first.",
                parent=owner,
            )
            return

        student_path = getattr(self, "table_photo_paths", {}).get(selected, "")
        aadhar_path = getattr(self, "table_aadhar_paths", {}).get(selected, "")

        student_abs = self._absolute_photo_path(student_path)
        aadhar_abs = self._absolute_photo_path(aadhar_path)

        student_exists = bool(student_path and os.path.isfile(student_abs))
        aadhar_exists = bool(aadhar_path and os.path.isfile(aadhar_abs))

        if not student_exists and not aadhar_exists:
            messagebox.showinfo(
                "Student Photos",
                "Student Photo and Aadhar Photo are not available for this student.",
                parent=owner,
            )
            return

        if Image is None or ImageTk is None:
            # Pillow is optional. If it is unavailable, open both files
            # with the Windows default image viewer where possible.
            paths = [path for path, exists in ((student_abs, student_exists), (aadhar_abs, aadhar_exists)) if exists]
            for path in paths:
                try:
                    os.startfile(path)
                except Exception:
                    pass
            if not paths:
                messagebox.showinfo(
                    "Student Photos",
                    "No photo is available.",
                    parent=owner,
                )
            return

        preview = tk.Toplevel(owner)
        preview.title("Student Photos")
        preview.configure(bg=BG)
        preview.resizable(True, True)
        preview.geometry("900x560")
        preview.minsize(650, 420)
        preview.transient(owner)

        header = tk.Frame(preview, bg=HEADER, height=62)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text="STUDENT PHOTOS",
            font=(FONT, 16, "bold"),
            bg=HEADER,
            fg=WHITE,
        ).pack(anchor="w", padx=22, pady=(10, 0))
        tk.Label(
            header,
            text="Student Photo + Aadhar Photo",
            font=(FONT, 9),
            bg=HEADER,
            fg="#D8E9FB",
        ).pack(anchor="w", padx=22)

        body = tk.Frame(preview, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=18)
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        def photo_card(parent, title, path, exists):
            card = tk.Frame(
                parent,
                bg=WHITE,
                highlightbackground=BORDER,
                highlightthickness=1,
            )
            card.pack(fill="both", expand=True)

            tk.Label(
                card,
                text=title,
                font=(FONT, 12, "bold"),
                bg=WHITE,
                fg=HEADER,
            ).pack(pady=(14, 8))

            image_frame = tk.Frame(
                card,
                bg="#EAF1F8",
                width=360,
                height=360,
            )
            image_frame.pack(fill="both", expand=True, padx=14, pady=(0, 10))
            image_frame.pack_propagate(False)

            if exists:
                try:
                    image = Image.open(path).convert("RGB")
                    image.thumbnail((330, 315), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(image)
                    label = tk.Label(image_frame, image=photo, bg="#EAF1F8")
                    label.image = photo
                    label.pack(expand=True)
                except Exception:
                    tk.Label(
                        image_frame,
                        text="PHOTO\nNOT FOUND",
                        font=(FONT, 12, "bold"),
                        bg="#EAF1F8",
                        fg=MUTED,
                    ).pack(expand=True)
            else:
                tk.Label(
                    image_frame,
                    text="PHOTO\nNOT ADDED",
                    font=(FONT, 12, "bold"),
                    bg="#EAF1F8",
                    fg=MUTED,
                ).pack(expand=True)

            return card

        left = tk.Frame(body, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        right = tk.Frame(body, bg=BG)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        photo_card(left, "Student Photo", student_abs, student_exists)
        photo_card(right, "Aadhar Photo", aadhar_abs, aadhar_exists)

        tk.Button(
            preview,
            text="CLOSE",
            command=preview.destroy,
            font=(FONT, 10, "bold"),
            bg=SECONDARY,
            fg=WHITE,
            activebackground=SECONDARY_HOVER,
            activeforeground=WHITE,
            relief="flat",
            bd=0,
            cursor="hand2",
            width=12,
            pady=7,
        ).pack(pady=(0, 14))

    # =========================================================
    # DELETE
    # =========================================================
    def open_delete_window(self):
        win = tk.Toplevel(self.window)
        win.title("Delete Student")
        win.configure(bg=BG)
        win.resizable(True, True)
        win.geometry("900x560")
        win.minsize(750, 500)
        win.transient(self.window)

        self._make_header(
            win,
            "DELETE STUDENT",
            "Delete a student record using Student ID",
        )

        card = tk.Frame(
            win,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1,
        )
        card.pack(
            fill="x",
            padx=35,
            pady=35,
        )

        tk.Label(
            card,
            text="Student ID",
            font=(FONT, 11, "bold"),
            bg=WHITE,
            fg=TEXT,
        ).pack(pady=(28, 7))

        vcmd = (
            win.register(self.validate_id),
            "%P",
        )

        entry = tk.Entry(
            card,
            width=28,
            font=(FONT, 11),
            relief="solid",
            bd=1,
            validate="key",
            validatecommand=vcmd,
        )
        entry.pack(
            pady=5,
            ipady=5,
        )

        tk.Label(
            card,
            text="Only numeric Student ID is allowed.",
            font=(FONT, 9),
            bg=WHITE,
            fg=MUTED,
        ).pack(pady=(3, 18))

        def delete():
            student_id = entry.get().strip()

            if not student_id:
                messagebox.showwarning(
                    "Required",
                    "Please enter Student ID.",
                    parent=win,
                )
                entry.focus_set()
                return

            if not messagebox.askyesno(
                "Confirm Delete",
                f"Are you sure you want to delete Student ID {student_id}?",
                parent=win,
            ):
                return

            connection = get_connection()
            if connection is None:
                return

            cursor = None

            try:
                cursor = connection.cursor()

                cursor.execute(
                    "SELECT photo FROM students WHERE student_id=%s",
                    (student_id,),
                )
                result = cursor.fetchone()
                photo_path = result[0] if result else ""

                cursor.execute(
                    "DELETE FROM students WHERE student_id=%s",
                    (student_id,),
                )

                connection.commit()

                if cursor.rowcount == 0:
                    messagebox.showwarning(
                        "Not Found",
                        "Student ID not found.",
                        parent=win,
                    )
                else:
                    self._delete_student_photo_files(student_id)
                    self._delete_aadhar_photo_files(student_id)

                    messagebox.showinfo(
                        "Success",
                        "Student deleted successfully.",
                        parent=win,
                    )
                    entry.delete(0, tk.END)

            except Exception as exc:
                try:
                    connection.rollback()
                except Exception:
                    pass

                messagebox.showerror(
                    "Database Error",
                    str(exc),
                    parent=win,
                )

            finally:
                if cursor:
                    cursor.close()
                connection.close()

        self._button(
            card,
            "DELETE STUDENT",
            delete,
            DANGER,
            18,
            1,
        ).pack(pady=(0, 30))

        entry.focus_set()

    # =========================================================
    # REFRESH / STUDENT RECORDS
    # =========================================================
    def open_refresh_window(self):
        win = tk.Toplevel(self.window)
        win.title("Student Records")
        win.configure(bg=BG)
        # Use the normal Windows title bar so the standard
        # Minimize (-), Maximize/Restore (□) and Close (X)
        # buttons are visible.  Do NOT use overrideredirect(True).
        win.overrideredirect(False)
        win.resizable(True, True)
        try:
            win.wm_attributes("-toolwindow", False)
        except tk.TclError:
            pass

        win.geometry("1180x680")
        win.minsize(1050, 640)

        # Keep this as a normal independent child window.
        # Using transient() can make Windows treat it like a dialog
        # and may hide the Minimize/Maximize controls.

        self._make_header(
            win,
            "STUDENT RECORDS",
            "View and manage all student information",
        )

        table = self.create_table(win)
        self.load_students(table)

        # Double-click any record to view BOTH Student Photo and Aadhar Photo.
        table.bind(
            "<Double-1>",
            lambda _event: self.open_both_photos_from_table(table),
        )

        # Clicking either the combined Photo column or the Aadhar Photo
        # column also opens the two-photo preview.
        def photo_column_click(event):
            column = table.identify_column(event.x)
            if column in ("#0", "#16"):
                self.open_both_photos_from_table(table)
                return "break"

        table.bind("<ButtonRelease-1>", photo_column_click, add="+")

        self._button(
            win,
            "↻  REFRESH RECORDS",
            lambda: self.load_students(table),
            PRIMARY,
            18,
            1,
        ).pack(pady=10)

    # =========================================================
    # CLEAR
    # =========================================================
    def open_clear_window(self):
        win = tk.Toplevel(self.window)
        win.title("Clear Student Form")
        win.configure(bg=BG)
         # Use the normal Windows title bar so the standard
        # Minimize (-), Maximize/Restore (□) and Close (X)
        # buttons are visible.  Do NOT use overrideredirect(True).
        win.overrideredirect(False)
        win.resizable(True, True)
        try:
            win.wm_attributes("-toolwindow", False)
        except tk.TclError:
            pass

        win.geometry("1180x680")
        win.minsize(1050, 640)

        # Keep this as a normal independent child window.
        # Using transient() can make Windows treat it like a dialog
        # and may hide the Minimize/Maximize controls.
        self._make_header(
            win,
            "CLEAR STUDENT",
            "Clear all student form fields",
        )

        entries = self.create_student_form(
            win,
            include_id=True,
            photo_enabled=True,
        )

        self._button(
            win,
            "CLEAR ALL FIELDS",
            lambda: self.clear_form(entries, True),
            SECONDARY,
            20,
            1,
        ).pack(pady=10)

    def clear_form(self, entries, regenerate_id=False):
        for field, widget in entries.items():
            if field == "Photo Preview":
                try:
                    self._load_photo_for_label(
                        widget,
                        "",
                    )
                except Exception:
                    pass
                continue

            try:
                if isinstance(widget, ttk.Combobox):
                    widget.set("")

                elif isinstance(widget, tk.StringVar):
                    widget.set("")

                elif field == "Student ID":
                    widget.configure(state="normal")
                    widget.delete(0, tk.END)

                    if regenerate_id:
                        new_id = self.generate_student_id()
                        if new_id is not None:
                            widget.insert(0, new_id)

                    widget.configure(state="readonly")

                else:
                    widget.delete(0, tk.END)

            except tk.TclError:
                pass

        if "Name" in entries:
            try:
                entries["Name"].focus_set()
            except tk.TclError:
                pass

    # =========================================================
    # TABLE
    # =========================================================
    def create_table(self, parent, height=10, fixed_height=None):
        """Student table with vertical/horizontal scrolling and both photo indicators."""
        outer = tk.Frame(
            parent,
            bg=WHITE,
            highlightbackground=BORDER,
            highlightthickness=1,
        )

        if fixed_height is None:
            outer.pack(fill="both", expand=True, padx=25, pady=10)
        else:
            outer.pack(fill="x", expand=False, padx=18, pady=(0, 12))
            outer.configure(height=fixed_height)
            outer.pack_propagate(False)

        outer.grid_rowconfigure(0, weight=1)
        outer.grid_columnconfigure(0, weight=1)

        columns = (
            "student_id", "name", "father_name", "mother_name",
            "dob", "admission_date", "gender", "course",
            "department", "session", "mobile", "father_mobile",
            "aadhar_no", "email", "address", "aadhar_photo",
        )

        headings = {
            "student_id": "Student ID",
            "name": "Name",
            "father_name": "Father Name",
            "mother_name": "Mother Name",
            "dob": "DOB",
            "admission_date": "Admission Date",
            "gender": "Gender",
            "course": "Course",
            "department": "Department",
            "session": "Session",
            "mobile": "Mobile",
            "father_mobile": "Father Mobile",
            "aadhar_no": "Aadhar No",
            "email": "Email",
            "address": "Address",
            "aadhar_photo": "Aadhar Photo",
        }

        widths = {
            "student_id": 75, "name": 115, "father_name": 115,
            "mother_name": 115, "dob": 95, "admission_date": 120,
            "gender": 75, "course": 105, "department": 120,
            "session": 75, "mobile": 105, "father_mobile": 115,
            "aadhar_no": 125, "email": 145, "address": 150,
            "aadhar_photo": 105,
        }

        table = ttk.Treeview(
            outer,
            columns=columns,
            show="tree headings",
            style="Student.Treeview",
            height=height,
        )

        # The #0 image column contains a compact combined thumbnail:
        # Student photo on the left and Aadhar photo on the right.
        table.heading("#0", text="Photos")
        table.column("#0", width=95, minwidth=80, anchor="center", stretch=False)

        for column in columns:
            table.heading(column, text=headings[column])
            table.column(
                column,
                width=widths[column],
                minwidth=60,
                anchor="center",
                stretch=False,
            )

        ybar = ttk.Scrollbar(outer, orient="vertical", command=table.yview)
        xbar = ttk.Scrollbar(outer, orient="horizontal", command=table.xview)

        table.configure(
            yscrollcommand=ybar.set,
            xscrollcommand=xbar.set,
        )

        table.grid(row=0, column=0, sticky="nsew")
        ybar.grid(row=0, column=1, sticky="ns")
        xbar.grid(row=1, column=0, sticky="ew")

        tk.Frame(
            outer, bg=BG, width=16, height=16
        ).grid(row=1, column=1, sticky="nsew")

        self.table_photo_paths = {}
        self.table_aadhar_paths = {}
        self.table_images = {}

        return table

    def _make_combined_photo(self, student_path, aadhar_path):
        """Create one small table thumbnail containing both photos."""
        if Image is None or ImageTk is None:
            return ""

        student_abs = self._absolute_photo_path(student_path)
        aadhar_abs = self._absolute_photo_path(aadhar_path)

        if not (
            (student_path and os.path.isfile(student_abs))
            or (aadhar_path and os.path.isfile(aadhar_abs))
        ):
            return ""

        try:
            canvas_img = Image.new("RGB", (88, 48), "white")

            if student_path and os.path.isfile(student_abs):
                img = Image.open(student_abs).convert("RGB")
                img = ImageOps.fit(
                    img, (42, 44), method=Image.Resampling.LANCZOS
                )
                canvas_img.paste(img, (1, 2))

            if aadhar_path and os.path.isfile(aadhar_abs):
                img = Image.open(aadhar_abs).convert("RGB")
                img = ImageOps.fit(
                    img, (42, 44), method=Image.Resampling.LANCZOS
                )
                canvas_img.paste(img, (45, 2))

            return ImageTk.PhotoImage(canvas_img)
        except Exception:
            return ""

    def load_students(self, table):
        for item in table.get_children():
            table.delete(item)

        self.table_photo_paths = {}
        self.table_aadhar_paths = {}
        self.table_images = {}

        if not self.ensure_student_table():
            return

        connection = get_connection()
        if connection is None:
            return

        cursor = None

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT
                    student_id, name, father_name, mother_name,
                    dob, admission_date, gender, course,
                    department, session, mobile, father_mobile,
                    aadhar_no, email, address, photo, aadhar_photo
                FROM students
                ORDER BY CAST(student_id AS UNSIGNED), student_id
                """
            )

            for row in cursor.fetchall():
                self.insert_table_row(table, row)

        except Exception as exc:
            messagebox.showerror(
                "Database Error",
                str(exc),
                parent=self.window,
            )

        finally:
            if cursor:
                cursor.close()
            connection.close()

    def insert_table_row(self, table, row):
        """
        Row order:
        0-14 = normal displayed values
        15 = student photo path
        16 = Aadhar photo path
        """
        normal_values = []

        for index, value in enumerate(row[:15]):
            if value is None:
                normal_values.append("")
            elif index in (4, 5):
                normal_values.append(self.format_db_date(value))
            else:
                normal_values.append(str(value))

        student_photo_path = row[15] if len(row) > 15 else ""
        aadhar_photo_path = row[16] if len(row) > 16 else ""

        # The Aadhar Photo column shows whether the actual image is available.
        aadhar_abs = self._absolute_photo_path(aadhar_photo_path)
        if aadhar_photo_path and os.path.isfile(aadhar_abs):
            normal_values.append("✓ Available")
        else:
            normal_values.append("Not Available")

        image_ref = self._make_combined_photo(
            student_photo_path,
            aadhar_photo_path,
        )

        if image_ref:
            key = f"{id(table)}_{len(table.get_children())}"
            self.table_images[key] = image_ref

        item = table.insert(
            "",
            "end",
            values=normal_values,
            image=image_ref if image_ref else "",
        )

        self.table_photo_paths[item] = student_photo_path
        self.table_aadhar_paths[item] = aadhar_photo_path

    # =========================================================
    # CLOSE
    # =========================================================
    def close(self):
        try:
            self.window.destroy()
        except tk.TclError:
            pass


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()

    try:
        StudentSystem(root)
        root.mainloop()
    except Exception as exc:
        messagebox.showerror(
            "Student Module Error",
            str(exc),
        )




