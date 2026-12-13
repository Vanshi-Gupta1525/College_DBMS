# -------------------- PDF PRINT SUPPORT --------------------
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors as rl_colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.utils import ImageReader
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

import os                                   # FIX: 'os' was used but never imported
import re
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
from pathlib import Path

try:
    from tkcalendar import Calendar
except ImportError:
    Calendar = None

from db import get_connection

# =============================================================
# PROFESSIONAL COLLEGE DBMS THEME - SAME STYLE AS STUDENT MODULE
# =============================================================
BG = "#F4F7FB"
HEADER = "#0B3B78"
PRIMARY = "#1976D2"
PRIMARY_HOVER = "#1565C0"
SUCCESS = "#2EAD67"
SUCCESS_HOVER = "#238B52"
DANGER = "#E53935"
DANGER_HOVER = "#C62828"
SECONDARY = "#667085"
SECONDARY_HOVER = "#475467"
WHITE = "#FFFFFF"
CARD_BG = WHITE                             # FIX: CARD_BG was used but never defined
TEXT = "#17324D"
MUTED = "#667085"
BORDER = "#D8E2EF"
ERROR = "#C62828"
READONLY_BG = "#EEF2F7"
FONT = "Arial"

# Same department list used in the Student Module.
DEPARTMENTS = [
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
]

BASE_DIR = Path(__file__).resolve().parent
TEACHER_PHOTO_DIR = BASE_DIR / "teacher_photos"
AADHAR_PHOTO_DIR = BASE_DIR / "teacher_aadhar_photos"
TEACHER_PHOTO_DIR.mkdir(exist_ok=True)
AADHAR_PHOTO_DIR.mkdir(exist_ok=True)

TEACHER_COLUMNS = (
    "teacher_id", "name", "gender", "dob", "subject", "department",
    "qualification", "mobile", "email", "address", "aadhar_no",
    "teacher_photo", "aadhar_photo",
)


class TeacherSystem:
    """Teacher Management with Student-Management-style operation window."""

    def __init__(self, parent):
        self.parent = parent
        self.conn = None
        self.cursor = None
        self.operation_window = None
        self.open_windows = []
        self.details_windows = {}           # teacher_id -> open details window
        self.photo_refs = {}
        self.current_teacher_photo = ""
        self.current_aadhar_photo = ""

        try:
            self.conn = get_connection()
            if self.conn is None:
                messagebox.showerror("Database Error", "Database connection failed.")
                return
            self.cursor = self.conn.cursor()
            self.create_teachers_table()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            self.close_window()
            return

        self._configure_style()
        self._build_operation_window()

    # =========================================================
    # STYLE
    # =========================================================
    def _configure_style(self):
        style = ttk.Style(self.parent)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Teacher.TCombobox",
            fieldbackground=WHITE,
            background=WHITE,
            foreground=TEXT,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
            padding=5,
            font=(FONT, 10),
        )
        style.map(
            "Teacher.TCombobox",
            fieldbackground=[("readonly", WHITE)],
            foreground=[("readonly", TEXT)],
        )
        style.configure(
            "Teacher.Treeview",
            background=WHITE,
            fieldbackground=WHITE,
            foreground=TEXT,
            rowheight=34,
            font=(FONT, 9),
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
        )
        style.configure(
            "Teacher.Treeview.Heading",
            background=HEADER,
            foreground=WHITE,
            font=(FONT, 9, "bold"),
            relief="flat",
            padding=8,
        )
        style.map(
            "Teacher.Treeview",
            background=[("selected", "#DCEBFF")],
            foreground=[("selected", TEXT)],
        )

    @staticmethod
    def _active_color(color):
        return {
            PRIMARY: PRIMARY_HOVER,
            SUCCESS: SUCCESS_HOVER,
            DANGER: DANGER_HOVER,
            SECONDARY: SECONDARY_HOVER,
        }.get(color, color)

    def _button(self, parent, text, command, bg=PRIMARY, width=13):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=(FONT, 10, "bold"),
            width=width,
            height=1,
            bg=bg,
            fg=WHITE,
            activebackground=self._active_color(bg),
            activeforeground=WHITE,
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=7,
            pady=7,
        )

    def _prepare_window(self, win, title, geometry="1120x680", minsize=(850, 520)):
        win.title(title)
        win.overrideredirect(False)
        win.resizable(True, True)
        try:
            win.wm_attributes("-toolwindow", False)
        except tk.TclError:
            pass
        win.geometry(geometry)
        win.minsize(*minsize)
        try:
            win.state("normal")
        except tk.TclError:
            pass
        win.configure(bg=BG)
        return win

    def _header(self, win, title, subtitle):
        header = tk.Frame(win, bg=HEADER, height=86)
        header.pack(fill="x")
        header.pack_propagate(False)

        left = tk.Frame(header, bg=HEADER)
        left.pack(fill="both", expand=True, padx=28)

        tk.Label(
            left,
            text="▰  " + title,
            font=(FONT, 21, "bold"),
            bg=HEADER,
            fg=WHITE,
        ).pack(anchor="w", pady=(12, 0))

        tk.Label(
            left,
            text=subtitle,
            font=(FONT, 10),
            bg=HEADER,
            fg="#D8E9FB",
        ).pack(anchor="w", pady=(1, 0))

    # =========================================================
    # OPERATION WINDOW
    # =========================================================
    def _build_operation_window(self):
        win = tk.Toplevel(self.parent)
        self.operation_window = win
        self._prepare_window(win, "Teacher Management", "1040x650", (850, 560))
        win.transient(self.parent)
        win.protocol("WM_DELETE_WINDOW", self.close_window)

        self._header(win, "TEACHER MANAGEMENT", "Select an operation to manage teacher records")

        body = tk.Frame(win, bg=BG)
        body.pack(fill="both", expand=True, padx=28, pady=22)

        tk.Label(body, text="Teacher Operations", font=(FONT, 20, "bold"), bg=BG, fg=TEXT).pack(anchor="w")
        tk.Label(body, text="Choose an operation to continue", font=(FONT, 9), bg=BG, fg=MUTED).pack(anchor="w", pady=(1, 14))

        grid = tk.Frame(body, bg=BG)
        grid.pack(fill="both", expand=True)
        grid.grid_columnconfigure(0, weight=1, uniform="op")
        grid.grid_columnconfigure(1, weight=1, uniform="op")
        for r in range(3):
            grid.grid_rowconfigure(r, weight=1, uniform="oprow")

        operations = [
            (0, 0, "+  ADD", "Add new teacher", SUCCESS, self.open_add_window),
            (0, 1, "✎  UPDATE", "Update teacher information", PRIMARY, self.open_update_window),
            (1, 0, "▣  SEARCH", "Search teacher records", PRIMARY, self.open_search_window),
            (1, 1, "⌫  DELETE", "Delete a teacher entry", DANGER, self.open_delete_window),
            (2, 0, "↻  RECORD", "View teacher records, details and print", PRIMARY, self.open_record_window),
            (2, 1, "✧  CLEAR", "Clear teacher form fields", SECONDARY, self.open_clear_window),
        ]

        for row, col, title, subtitle, color, command in operations:
            card = tk.Frame(grid, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
            card.grid(row=row, column=col, sticky="nsew", padx=6, pady=6)

            info = tk.Frame(card, bg=WHITE)
            info.pack(side="left", fill="both", expand=True, padx=14, pady=12)
            tk.Label(info, text=title, font=(FONT, 12, "bold"), bg=WHITE, fg=color).pack(anchor="w")
            tk.Label(info, text=subtitle, font=(FONT, 8), bg=WHITE, fg=MUTED).pack(anchor="w", pady=(3, 0))
            self._button(card, "OPEN", command, color, 9).pack(side="right", padx=14, pady=14)

        bottom = tk.Frame(body, bg=BG)
        bottom.pack(fill="x", pady=(8, 0))
        self._button(bottom, "✕  CLOSE", self.close_window, DANGER, 13).pack()
        win.update_idletasks()

    # =========================================================
    # VALIDATION
    # =========================================================
    @staticmethod
    def validate_name(value):
        return value == "" or bool(re.fullmatch(r"[A-Za-z .'-]*", value))

    @staticmethod
    def validate_digits(value, maximum):
        return value == "" or (value.isdigit() and len(value) <= maximum)

    @staticmethod
    def validate_id(value):
        return TeacherSystem.validate_digits(value, 10)

    @staticmethod
    def validate_mobile(value):
        return TeacherSystem.validate_digits(value, 10)

    @staticmethod
    def validate_aadhar(value):
        return TeacherSystem.validate_digits(value, 12)

    @staticmethod
    def validate_email(value):
        return value == "" or bool(re.fullmatch(r"[A-Za-z0-9@._+\-]*", value))

    @staticmethod
    def validate_general(value):
        return "\n" not in value and "\r" not in value and "\t" not in value

    @staticmethod
    def validate_date(value):
        if value == "":
            return True
        return bool(re.fullmatch(r"\d{0,2}[-/]?\d{0,2}[-/]?\d{0,4}", value))

    def _entry(self, parent, win, validator=None, width=18):
        kwargs = {
            "font": (FONT, 10), "relief": "solid", "bd": 1,
            "bg": WHITE, "fg": TEXT, "insertbackground": TEXT,
            "readonlybackground": READONLY_BG,
        }
        if validator is not None:
            kwargs["validate"] = "key"
            kwargs["validatecommand"] = (win.register(validator), "%P")
        return tk.Entry(parent, width=width, **kwargs)

    def _field(self, parent, win, label, row, col, validator=None, width=18, hint=None):
        block = tk.Frame(parent, bg=WHITE)
        block.grid(row=row, column=col, sticky="nsew", padx=5, pady=3)
        tk.Label(block, text=label, font=(FONT, 8, "bold"), bg=WHITE, fg=TEXT).pack(anchor="w")
        entry = self._entry(parent=block, win=win, validator=validator, width=max(12, width - 2))
        entry.pack(fill="x", pady=(2, 0), ipady=1)
        if hint:
            tk.Label(block, text=hint, font=(FONT, 6), bg=WHITE, fg=MUTED).pack(anchor="w", pady=(1, 0))
        return entry

    # =========================================================
    # DATE PICKER - SAME STYLE/BEHAVIOR AS STUDENT MODULE
    # =========================================================
    def _date_picker(self, parent_win, target_entry):
        """Open the same tkcalendar-style DOB popup used by Student."""
        if Calendar is None:
            messagebox.showerror(
                "Calendar Not Available",
                "tkcalendar is not installed.\n\nRun:\npip install tkcalendar",
                parent=parent_win,
            )
            return

        calendar_window = tk.Toplevel(parent_win)
        calendar_window.title("Select DOB")
        calendar_window.configure(bg=WHITE)
        calendar_window.resizable(False, False)
        calendar_window.transient(parent_win)

        # Preferred position: directly BELOW the DOB field.
        try:
            parent_win.update_idletasks()
            target_entry.update_idletasks()
            popup_x = target_entry.winfo_rootx()
            popup_y = target_entry.winfo_rooty() + target_entry.winfo_height() + 4
        except tk.TclError:
            popup_x = parent_win.winfo_rootx() + 20
            popup_y = parent_win.winfo_rooty() + parent_win.winfo_height() // 2

        selected = date.today()
        try:
            value = target_entry.get().strip()
            if value:
                selected = datetime.strptime(value, "%d-%m-%Y").date()
        except ValueError:
            pass

        tk.Label(
            calendar_window,
            text="SELECT DOB",
            font=(FONT, 11, "bold"),
            bg=HEADER,
            fg=WHITE,
            padx=18,
            pady=10,
        ).pack(fill="x")

        cal = Calendar(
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
        cal.pack(padx=12, pady=12)

        buttons = tk.Frame(calendar_window, bg=WHITE)
        buttons.pack(pady=(0, 12))

        def select_date():
            target_entry.delete(0, tk.END)
            target_entry.insert(0, cal.get_date())
            try:
                calendar_window.grab_release()
            except tk.TclError:
                pass
            calendar_window.destroy()
            try:
                parent_win.deiconify()
                parent_win.lift()
                parent_win.focus_force()
                target_entry.focus_set()
            except tk.TclError:
                pass

        def close_picker():
            try:
                calendar_window.grab_release()
            except tk.TclError:
                pass
            try:
                calendar_window.destroy()
            except tk.TclError:
                pass

        self._button(buttons, "SELECT DATE", select_date, SUCCESS, 14).pack(side="left", padx=5)
        self._button(buttons, "CANCEL", close_picker, SECONDARY, 11).pack(side="left", padx=5)

        calendar_window.protocol("WM_DELETE_WINDOW", close_picker)
        calendar_window.update_idletasks()

        popup_w = calendar_window.winfo_width()
        popup_h = calendar_window.winfo_height()
        screen_w = calendar_window.winfo_screenwidth()
        screen_h = calendar_window.winfo_screenheight()

        if popup_x + popup_w > screen_w - 8:
            popup_x = screen_w - popup_w - 8
        if popup_x < 8:
            popup_x = 8

        if popup_y + popup_h > screen_h - 8:
            # If the bottom area is not large enough, put it above DOB.
            popup_y = target_entry.winfo_rooty() - popup_h - 4
        if popup_y < 8:
            popup_y = 8

        calendar_window.geometry(f"{popup_w}x{popup_h}+{popup_x}+{popup_y}")
        calendar_window.lift()
        calendar_window.grab_set()

    # =========================================================
    # PHOTO HELPERS
    # =========================================================
    def _choose_photo(self, entry, kind, preview_label=None, parent_win=None):
        file_path = filedialog.askopenfilename(
            title="Choose Photo",
            parent=parent_win,
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.webp"),
                ("JPG files", "*.jpg *.jpeg"),
                ("PNG files", "*.png"),
                ("All files", "*.*"),
            ],
        )
        if not file_path:
            return

        suffix = Path(file_path).suffix.lower()
        if suffix not in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
            messagebox.showwarning("Photo Validation", "Please choose JPG, JPEG, PNG, BMP or WEBP image.")
            return

        entry.delete(0, tk.END)
        entry.insert(0, file_path)
        if preview_label is not None:
            self._show_photo_preview(preview_label, file_path)

    def _resolve_photo_path(self, path, kind, teacher_id):
        """Find the real photo file even if the saved path is old, relative or the project was moved.
        kind = 'teacher' or 'aadhar'. Returns '' when no photo file can be found."""
        folder = TEACHER_PHOTO_DIR if kind == "teacher" else AADHAR_PHOTO_DIR
        candidates = []
        text = str(path).strip() if path else ""
        if text and text != "Not Added":
            saved = Path(text)
            candidates.append(saved)
            candidates.append(BASE_DIR / saved)
            candidates.append(folder / saved.name)
        for ext in (".jpg", ".jpeg", ".png", ".bmp", ".webp"):
            candidates.append(folder / f"{kind}_{teacher_id}{ext}")
        for candidate in candidates:
            try:
                if candidate.is_file():
                    return str(candidate)
            except OSError:
                pass
        return ""

    def _load_tk_image(self, path, max_w, max_h):
        """Return (PhotoImage, '') on success or (None, reason_text) when the photo cannot be shown."""
        if not path or not os.path.isfile(str(path)):
            return None, "PHOTO\nNOT AVAILABLE"
        try:
            from PIL import Image, ImageTk
        except ImportError:
            Image = None
        if Image is not None:
            try:
                img = Image.open(str(path)).convert("RGB")
                img.thumbnail((max_w, max_h), Image.LANCZOS)
                return ImageTk.PhotoImage(img), ""
            except Exception:
                return None, "UNABLE TO OPEN\nTHIS PHOTO"
        # Pillow is not installed: Tk itself can only show PNG / GIF.
        try:
            photo = tk.PhotoImage(file=str(path))
            factor = max(1, -(-photo.width() // max_w), -(-photo.height() // max_h))
            if factor > 1:
                photo = photo.subsample(factor, factor)
            return photo, ""
        except tk.TclError:
            return None, "PHOTO FOUND BUT CANNOT BE SHOWN\nRun:  pip install pillow"

    def _show_photo_preview(self, label, path):
        """Show the photo inside the form preview label (or the placeholder text)."""
        photo, message = self._load_tk_image(path, 123, 93)
        if photo is not None:
            label.configure(image=photo, text="")
            label.image = photo
        else:
            label.configure(image="", text="TEACHER\nPHOTO" if not path else message)
            label.image = None

    def _save_photo(self, source, folder, prefix, teacher_id):
        if not source:
            return None
        source_path = Path(source)
        if not source_path.exists():
            return None
        extension = source_path.suffix.lower()
        if extension not in {".jpg", ".jpeg", ".png", ".bmp", ".webp"}:
            return None
        destination = folder / f"{prefix}_{teacher_id}{extension}"
        try:
            # If the photo is already the saved one (update mode), do not copy it again.
            if source_path.resolve() == destination.resolve():
                return str(destination)
            destination.write_bytes(source_path.read_bytes())
            return str(destination)
        except Exception:
            return None

    # =========================================================
    # AUTOMATIC TEACHER ID - SERIAL FROM 1
    # =========================================================
    def _next_teacher_id(self):
        """Return the smallest unused positive Teacher ID: 1, 2, 3..."""
        try:
            self.cursor.execute("SELECT teacher_id FROM teachers ORDER BY teacher_id")
            used = set()
            for row in self.cursor.fetchall():
                try:
                    value = int(row[0])
                    if value > 0:
                        used.add(value)
                except (TypeError, ValueError):
                    pass

            teacher_id = 1
            while teacher_id in used:
                teacher_id += 1
            return teacher_id
        except Exception:
            return 1

    def _set_teacher_id(self, widget, teacher_id):
        """Set the ID while keeping the field read-only."""
        try:
            widget.configure(state="normal")
            widget.delete(0, tk.END)
            widget.insert(0, str(teacher_id))
            widget.configure(state="readonly")
        except tk.TclError:
            pass

    # =========================================================
    # FORM WINDOW (ADD / UPDATE / CLEAR)
    # =========================================================
    def _open_form(self, mode="add"):
        title_map = {
            "add": ("ADD TEACHER", "Enter teacher information and save the record", "1180x650"),
            "update": ("UPDATE TEACHER", "Search and select a teacher, edit the details and update", "1160x760"),
            "clear": ("CLEAR TEACHER", "Clear teacher form fields", "1180x650"),
        }
        title, subtitle, geometry = title_map[mode]

        win = tk.Toplevel(self.operation_window)
        self.open_windows.append(win)
        self._prepare_window(win, title.title(), geometry, (900, 560))
        self._header(win, title, subtitle)

        # FIX: horizontal scrollbar is packed at the BOTTOM first so it is always visible.
        wrap = tk.Frame(win, bg=BG)
        hbar = ttk.Scrollbar(win, orient="horizontal")
        hbar.pack(side="bottom", fill="x")
        wrap.pack(fill="both", expand=True)
        canvas = tk.Canvas(wrap, bg=BG, highlightthickness=0, bd=0)
        vbar = ttk.Scrollbar(wrap, orient="vertical", command=canvas.yview)
        hbar.configure(command=canvas.xview)
        canvas.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        vbar.pack(side="right", fill="y")

        content = tk.Frame(canvas, bg=BG)
        item = canvas.create_window((0, 0), window=content, anchor="nw", width=1120)

        def region(_event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def resize(event):
            canvas.itemconfigure(item, width=max(event.width, 1120))
            region()

        content.bind("<Configure>", region)
        canvas.bind("<Configure>", resize)

        def wheel(event):
            try:
                if event.state & 1:
                    canvas.xview_scroll(-int(event.delta / 120), "units")
                else:
                    canvas.yview_scroll(-int(event.delta / 120), "units")
            except tk.TclError:
                pass

        win.bind("<MouseWheel>", wheel, add="+")
        win.bind("<Shift-MouseWheel>", wheel, add="+")

        widgets = {}
        table = None

        # -----------------------------------------------------
        # UPDATE MODE: Step guide + search bar + table come FIRST
        # -----------------------------------------------------
        if mode == "update":
            tk.Label(
                content,
                text="①  Search and click a teacher in the table     ②  Edit the details below     ③  Click UPDATE",
                font=(FONT, 9, "bold"), bg=BG, fg=HEADER,
            ).pack(anchor="w", padx=20, pady=(10, 2))

            search_card = tk.Frame(content, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
            search_card.pack(fill="x", padx=18, pady=(2, 5))
            search_row = tk.Frame(search_card, bg=WHITE)
            search_row.pack(fill="x", padx=8, pady=4)
            tk.Label(search_row, text="SEARCH TEACHER", font=(FONT, 9, "bold"), bg=WHITE, fg=HEADER).pack(side="left", padx=(0, 5))
            update_search_entry = self._entry(search_row, win, self.validate_general, 22)
            update_search_entry.pack(side="left", padx=(0, 5), ipady=1)

            table = self._make_table(content, height=6, padx=18, pady=(0, 8))
            self._load_into_table(table)
            self._bind_table_wheel(table)

            def update_search():
                self._search_into_table(update_search_entry.get().strip(), table, silent_empty=True)

            def update_show_all():
                update_search_entry.delete(0, tk.END)
                self._load_into_table(table)

            self._button(search_row, "SEARCH", update_search, PRIMARY, 9).pack(side="left", padx=2)
            self._button(search_row, "SHOW ALL", update_show_all, SECONDARY, 9).pack(side="left", padx=2)
            update_search_entry.bind("<Return>", lambda _e: update_search())

            # Selecting a row (mouse OR keyboard) fills the form below.
            table.bind("<<TreeviewSelect>>", lambda _e: self._select_into_form(table, widgets))
            table.bind("<Button-1>", lambda e: self._photo_click(table, e), add="+")
            table.bind("<Double-1>", lambda e: self._photo_double_click(table, e))

        # -----------------------------------------------------
        # FORM CARD
        # -----------------------------------------------------
        card = tk.Frame(content, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill="x", padx=18, pady=12)

        form = tk.LabelFrame(card, text=" Teacher Information ", font=(FONT, 11, "bold"), bg=WHITE, fg=HEADER, bd=0, padx=8, pady=7)
        form.pack(fill="both", expand=True)
        for col in range(4):
            form.grid_columnconfigure(col, weight=1, uniform="teacher_form")

        id_hint = "Select a teacher from the table" if mode == "update" else "Auto generated" if mode == "add" else "Numbers only"
        widgets["teacher_id"] = self._field(form, win, "Teacher ID", 0, 0, self.validate_id, 16, id_hint)
        if mode == "add":
            self._set_teacher_id(widgets["teacher_id"], self._next_teacher_id())
        elif mode == "update":
            # FIX: Teacher ID cannot be edited in update mode (it comes from the selected row).
            widgets["teacher_id"].configure(state="readonly")
        widgets["name"] = self._field(form, win, "Name", 0, 1, self.validate_name, 18, "Letters, spaces, . ' and - only")

        gender_block = tk.Frame(form, bg=WHITE)
        gender_block.grid(row=0, column=2, sticky="nsew", padx=7, pady=5)
        tk.Label(gender_block, text="Gender", font=(FONT, 9, "bold"), bg=WHITE, fg=TEXT).pack(anchor="w")
        widgets["gender"] = ttk.Combobox(gender_block, values=["Male", "Female", "Other"], state="readonly", style="Teacher.TCombobox", width=17)
        widgets["gender"].pack(fill="x", pady=(3, 0), ipady=1)
        tk.Label(gender_block, text="Select Gender", font=(FONT, 7), bg=WHITE, fg=MUTED).pack(anchor="w")

        # DOB replaces AGE. Calendar button is immediately beside DOB field.
        dob_block = tk.Frame(form, bg=WHITE)
        dob_block.grid(row=0, column=3, sticky="nsew", padx=7, pady=5)
        tk.Label(dob_block, text="DOB", font=(FONT, 9, "bold"), bg=WHITE, fg=TEXT).pack(anchor="w")
        dob_row = tk.Frame(dob_block, bg=WHITE)
        dob_row.pack(fill="x", pady=(3, 0))
        widgets["dob"] = self._entry(dob_row, win, self.validate_date, 14)
        widgets["dob"].pack(side="left", fill="x", expand=True, ipady=2)
        tk.Button(dob_row, text="▣", command=lambda: self._date_picker(win, widgets["dob"]), bg=PRIMARY, fg=WHITE, relief="flat", bd=0, cursor="hand2", width=3).pack(side="left", padx=(4, 0), ipady=2)
        tk.Label(dob_block, text="DD-MM-YYYY", font=(FONT, 7), bg=WHITE, fg=MUTED).pack(anchor="w")

        widgets["subject"] = self._field(form, win, "Subject", 1, 0, self.validate_general, 18, "Subject taught")
        department_block = tk.Frame(form, bg=WHITE)
        department_block.grid(row=1, column=1, sticky="nsew", padx=7, pady=5)
        tk.Label(department_block, text="Department", font=(FONT, 9, "bold"), bg=WHITE, fg=TEXT).pack(anchor="w")
        widgets["department"] = ttk.Combobox(
            department_block,
            values=DEPARTMENTS,
            state="readonly",
            style="Teacher.TCombobox",
            width=17,
        )
        widgets["department"].pack(fill="x", pady=(3, 0), ipady=1)
        widgets["department"].set("")
        tk.Label(department_block, text="Select Department", font=(FONT, 7), bg=WHITE, fg=MUTED).pack(anchor="w")
        widgets["qualification"] = self._field(form, win, "Qualification", 1, 2, self.validate_general, 18, "Highest qualification")
        widgets["mobile"] = self._field(form, win, "Mobile No.", 1, 3, self.validate_mobile, 16, "Exactly 10 digits")

        widgets["email"] = self._field(form, win, "Email", 2, 0, self.validate_email, 18, "Example: teacher@gmail.com")
        widgets["address"] = self._field(form, win, "Address", 2, 1, self.validate_general, 18, "Teacher address")
        widgets["aadhar_no"] = self._field(form, win, "Aadhar No.", 2, 2, self.validate_aadhar, 16, "Exactly 12 digits")

        # Photo controls in the fourth column.
        photo_block = tk.Frame(form, bg=WHITE)
        photo_block.grid(row=2, column=3, sticky="nsew", padx=7, pady=5)
        tk.Label(photo_block, text="Teacher Photo", font=(FONT, 9, "bold"), bg=WHITE, fg=TEXT).pack(anchor="w")

        # FIX: preview sits in a fixed-size frame. Earlier the label had width/height set in
        # characters, which made the photo get cropped to a tiny size once an image was loaded.
        preview_box = tk.Frame(photo_block, width=125, height=95, bg="#EAF0F7")
        preview_box.pack(side="left", padx=(0, 6), pady=3)
        preview_box.pack_propagate(False)
        teacher_preview = tk.Label(preview_box, text="TEACHER\nPHOTO", bg="#EAF0F7", fg=MUTED)
        teacher_preview.pack(fill="both", expand=True)
        widgets["teacher_preview"] = teacher_preview

        teacher_photo_entry = self._entry(photo_block, win, self.validate_general, 1)
        teacher_photo_entry.pack_forget()
        self._button(
            photo_block, "CHOOSE PHOTO",
            lambda: self._choose_photo(teacher_photo_entry, "teacher", teacher_preview, win),
            PRIMARY, 14,
        ).pack(side="left", anchor="s", pady=3)
        widgets["teacher_photo"] = teacher_photo_entry

        aadhar_block = tk.Frame(form, bg=WHITE)
        aadhar_block.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=7, pady=5)
        tk.Label(aadhar_block, text="Aadhar Photo", font=(FONT, 9, "bold"), bg=WHITE, fg=TEXT).pack(anchor="w")
        aadhar_row = tk.Frame(aadhar_block, bg=WHITE)
        aadhar_row.pack(fill="x", pady=(3, 0))
        aadhar_photo_entry = self._entry(aadhar_row, win, self.validate_general, 55)
        aadhar_photo_entry.pack(side="left", fill="x", expand=True, ipady=2)
        self._button(aadhar_row, "CHOOSE", lambda: self._choose_photo(aadhar_photo_entry, "aadhar", parent_win=win), PRIMARY, 9).pack(side="left", padx=(5, 0))
        tk.Label(aadhar_block, text="JPG / PNG / JPEG / BMP / WEBP", font=(FONT, 7), bg=WHITE, fg=MUTED).pack(anchor="w")
        widgets["aadhar_photo"] = aadhar_photo_entry

        # -----------------------------------------------------
        # ACTION BUTTONS
        # -----------------------------------------------------
        def clear_form():
            # FIX: the mode is passed so Update/Clear windows do NOT receive an "Add" serial ID.
            self._clear_widgets(widgets, mode)
            if table is not None:
                table.selection_remove(*table.selection())

        if mode == "clear":
            action = clear_form
            action_text, action_color = "✧  CLEAR", SECONDARY
        elif mode == "add":
            action = lambda: self._add_from_form(widgets, win)
            action_text, action_color = "＋  ADD TEACHER", SUCCESS
        else:
            action = lambda: self._update_from_form(widgets, win, table)
            action_text, action_color = "✎  UPDATE", PRIMARY

        actions = tk.Frame(content, bg=BG)
        actions.pack(fill="x", padx=18, pady=(0, 12))
        self._button(actions, action_text, action, action_color, 16).pack(side="left", padx=3)
        self._button(actions, "✧  CLEAR", clear_form, SECONDARY, 12).pack(side="left", padx=3)
        self._button(actions, "✕  CLOSE", win.destroy, DANGER, 12).pack(side="left", padx=3)

        win.update_idletasks()
        region()
        return win

    # =========================================================
    # SEARCH WINDOW
    # =========================================================
    def open_search_window(self):
        win = tk.Toplevel(self.operation_window)
        self.open_windows.append(win)
        self._prepare_window(win, "Search Teacher", "1220x680", (900, 540))
        self._header(win, "SEARCH TEACHER", "Search by Teacher ID, Name, Department or Subject")

        body = tk.Frame(win, bg=BG)
        body.pack(fill="both", expand=True)
        search_card = tk.Frame(body, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        search_card.pack(fill="x", padx=18, pady=12)
        row = tk.Frame(search_card, bg=WHITE)
        row.pack(fill="x", padx=8, pady=7)
        tk.Label(row, text="Teacher ID / Name", font=(FONT, 9, "bold"), bg=WHITE, fg=HEADER).pack(side="left", padx=(0, 5))
        entry = self._entry(row, win, self.validate_general, 22)
        entry.pack(side="left", padx=(0, 5), ipady=2)
        table = self._make_table(body, height=12, padx=18, pady=(0, 14))

        def search():
            self._search_into_table(entry.get().strip(), table)

        def show_all():
            entry.delete(0, tk.END)
            self._load_into_table(table)

        self._button(row, "SEARCH", search, PRIMARY, 10).pack(side="left", padx=2)
        self._button(row, "SHOW ALL", show_all, SECONDARY, 10).pack(side="left", padx=2)
        self._button(row, "CLOSE", win.destroy, DANGER, 9).pack(side="left", padx=2)
        entry.bind("<Return>", lambda _e: search())
        table.bind("<Button-1>", lambda e: self._photo_click(table, e), add="+")
        table.bind("<Double-1>", lambda e: self._photo_double_click(table, e))
        self._bind_table_wheel(table)
        self._load_into_table(table)
        entry.focus_set()

    # =========================================================
    # RECORD WINDOW  ->  click a teacher to open full details
    # =========================================================
    def open_record_window(self):
        win = tk.Toplevel(self.operation_window)
        self.open_windows.append(win)
        self._prepare_window(win, "Teacher Records", "1220x680", (900, 540))
        self._header(
            win,
            "TEACHER RECORDS",
            "Click any teacher record to view complete information and print it",
        )

        body = tk.Frame(win, bg=BG)
        body.pack(fill="both", expand=True)

        table = self._make_table(body, height=14, padx=18, pady=12)
        self._load_into_table(table)
        self._bind_table_wheel(table)

        # Single click on a row opens that teacher's detail window.
        table.bind("<ButtonRelease-1>", lambda event, t=table: self._record_row_click(event, t), add="+")
        table.bind("<Return>", lambda _e, t=table: self._open_selected_details(t))

        bottom = tk.Frame(body, bg=BG)
        bottom.pack(fill="x", padx=18, pady=(0, 10))

        self._button(bottom, "👁  VIEW DETAILS", lambda t=table: self._open_selected_details(t), SUCCESS, 16).pack(side="left", padx=3)
        self._button(bottom, "↻  REFRESH", lambda: self._load_into_table(table), PRIMARY, 12).pack(side="left", padx=3)
        self._button(bottom, "✕  CLOSE", win.destroy, DANGER, 12).pack(side="left", padx=3)

        tk.Label(
            bottom,
            text="• Click a teacher record to open the complete details window (with Print option).",
            font=(FONT, 10), bg=BG, fg=MUTED,
        ).pack(side="left", padx=15)

    def _record_row_click(self, event, table):
        try:
            item = table.identify_row(event.y)
            if not item:
                return
            table.selection_set(item)
            table.focus(item)
            values = table.item(item, "values")
            if values:
                self._open_teacher_record_details(values[0])
        except Exception as e:
            messagebox.showerror("Teacher Details Error", str(e))

    def _open_selected_details(self, table):
        selected = table.selection()
        if not selected:
            messagebox.showwarning("Teacher Details", "Please click a teacher record first.")
            return
        values = table.item(selected[0], "values")
        if values:
            self._open_teacher_record_details(values[0])

    def _fetch_teacher(self, teacher_id):
        """Read ONE complete teacher row straight from the database (exact values, real photo paths)."""
        try:
            self.cursor.execute("""
                SELECT teacher_id, name, gender, dob, subject, department,
                       qualification, mobile, email, address, aadhar_no,
                       teacher_photo, aadhar_photo
                FROM teachers
                WHERE teacher_id=%s
            """, (int(teacher_id),))
            row = self.cursor.fetchone()
            if not row:
                return None
            row = list(row)
            row[11] = self._resolve_photo_path(row[11], "teacher", row[0])
            row[12] = self._resolve_photo_path(row[12], "aadhar", row[0])
            return tuple(row)
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            return None

    # ---------------------------------------------------------
    # TEACHER DETAILS WINDOW (all information + print options)
    # ---------------------------------------------------------
    def _open_teacher_record_details(self, teacher_id):
        key = str(teacher_id)

        # If this teacher's window is already open, just bring it to the front.
        existing = self.details_windows.get(key)
        try:
            if existing is not None and existing.winfo_exists():
                existing.deiconify()
                existing.lift()
                existing.focus_force()
                return
        except tk.TclError:
            pass

        row = self._fetch_teacher(teacher_id)
        if not row:
            messagebox.showerror("Teacher Details", "Teacher record was not found.")
            return
        row = tuple(row[:13])

        win = tk.Toplevel(self.operation_window)
        self.open_windows.append(win)
        self.details_windows[key] = win

        # Window size is limited to the screen so the buttons are never pushed off-screen.
        screen_w, screen_h = win.winfo_screenwidth(), win.winfo_screenheight()
        width = min(980, screen_w - 80)
        height = min(720, screen_h - 140)
        pos_x = max(0, (screen_w - width) // 2)
        pos_y = max(0, (screen_h - height) // 2 - 20)

        # NOTE: this window is intentionally NOT 'transient', so Windows shows the
        # Minimize, Maximize and Close buttons in its title bar.
        self._prepare_window(win, f"Teacher Details - {row[0]}", f"{width}x{height}+{pos_x}+{pos_y}", (700, 480))
        self._header(win, "TEACHER DETAILS", f"Complete record of {row[1] or 'Teacher'}")

        def on_close():
            self.details_windows.pop(key, None)
            try:
                if win in self.open_windows:
                    self.open_windows.remove(win)
            except ValueError:
                pass
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", on_close)

        # Action bar sits directly under the header, so Print is ALWAYS visible.
        toolbar = tk.Frame(win, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        toolbar.pack(fill="x")
        buttons = tk.Frame(toolbar, bg=WHITE)
        buttons.pack(fill="x", padx=22, pady=8)
        self._button(buttons, "🖨  PRINT", lambda r=row, w=win: self._print_teacher_record(r, w), SUCCESS, 14).pack(side="left", padx=(0, 8))
        self._button(buttons, "💾  SAVE AS PDF", lambda r=row, w=win: self._save_teacher_pdf(r, w), PRIMARY, 16).pack(side="left", padx=(0, 8))
        self._button(buttons, "✕  CLOSE", on_close, DANGER, 12).pack(side="left")

        outer = tk.Frame(win, bg=BG)
        outer.pack(fill="both", expand=True)

        canvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        content = tk.Frame(canvas, bg=BG)
        canvas_window = canvas.create_window((0, 0), window=content, anchor="nw")
        content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(canvas_window, width=e.width))

        # ---- Personal & professional information ----
        form = tk.Frame(content, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER)
        form.pack(fill="x", padx=22, pady=18)

        tk.Label(
            form, text="PERSONAL & PROFESSIONAL INFORMATION",
            font=(FONT, 14, "bold"), bg=CARD_BG, fg=TEXT,
        ).grid(row=0, column=0, columnspan=4, sticky="w", padx=18, pady=(16, 12))

        fields = [
            ("Teacher ID", row[0]),
            ("Name", row[1]),
            ("Gender", row[2]),
            ("Date of Birth", row[3]),
            ("Subject", row[4]),
            ("Department", row[5]),
            ("Qualification", row[6]),
            ("Mobile No.", row[7]),
            ("Email", row[8]),
            ("Aadhar No.", row[10]),
            ("Address", row[9]),
        ]

        for i, (label, value) in enumerate(fields):
            r = i // 2 + 1
            c = (i % 2) * 2
            tk.Label(
                form, text=label, font=(FONT, 9, "bold"), bg=CARD_BG, fg=MUTED,
            ).grid(row=r, column=c, sticky="nw", padx=(18, 8), pady=(8, 2))
            tk.Label(
                form,
                text=str(value) if value not in (None, "") else "Not Provided",
                font=(FONT, 11), bg=CARD_BG, fg=TEXT,
                anchor="w", justify="left", wraplength=310,
            ).grid(row=r, column=c + 1, sticky="ew", padx=(0, 18), pady=(8, 2))

        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(3, weight=1)
        tk.Frame(form, bg=CARD_BG, height=10).grid(row=20, column=0)

        # ---- Photos ----
        photos = tk.Frame(content, bg=BG)
        photos.pack(fill="x", padx=22, pady=(0, 18))

        tk.Label(
            photos, text="DOCUMENTS & PHOTOS (click a photo to enlarge)",
            font=(FONT, 14, "bold"), bg=BG, fg=TEXT,
        ).pack(anchor="w", pady=(0, 10))

        photo_row = tk.Frame(photos, bg=BG)
        photo_row.pack(fill="x")
        photo_row.grid_columnconfigure(0, weight=1, uniform="photo")
        photo_row.grid_columnconfigure(1, weight=1, uniform="photo")
        self._details_photo_card(photo_row, "Teacher Photo", row[11]).grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self._details_photo_card(photo_row, "Aadhar Photo", row[12]).grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        def wheel(event):
            try:
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            except Exception:
                pass

        win.bind("<MouseWheel>", wheel, add="+")

        win.lift()
        win.focus_force()

    def _details_photo_card(self, parent, title, path):
        card = tk.Frame(parent, bg=CARD_BG, highlightthickness=1, highlightbackground=BORDER)

        tk.Label(card, text=title, font=(FONT, 11, "bold"), bg=CARD_BG, fg=TEXT).pack(anchor="w", padx=12, pady=(10, 6))

        preview = tk.Frame(card, bg=CARD_BG, height=200)
        preview.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        preview.pack_propagate(False)

        photo, message = self._load_tk_image(path, 320, 190)
        if photo is not None:
            label = tk.Label(preview, image=photo, bg=CARD_BG, cursor="hand2")
            label.image = photo
            label.pack(expand=True)
            label.bind("<Button-1>", lambda _e, t=title, p=path: self._open_photo_preview(t, p))
        else:
            tk.Label(
                preview, text=message, font=(FONT, 11),
                bg=CARD_BG, fg=MUTED, justify="center",
            ).pack(expand=True)

        return card

    # ---------------------------------------------------------
    # PDF / PRINT
    # ---------------------------------------------------------
    @staticmethod
    def _pdf_filename(row):
        safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", str(row[1] or "Teacher")).strip("_") or "Teacher"
        return f"Teacher_Record_{row[0]}_{safe_name}.pdf"

    def _reportlab_ready(self):
        if not REPORTLAB_AVAILABLE:
            messagebox.showerror(
                "Print Error",
                "PDF printing requires ReportLab.\n\nInstall it once using:\npip install reportlab",
            )
            return False
        return True

    def _build_teacher_pdf(self, row, pdf_path):
        """Create the printable teacher record PDF at pdf_path."""
        (
            teacher_id, name, gender, dob, subject, department,
            qualification, mobile, email, address, aadhar_no,
            teacher_photo, aadhar_photo,
        ) = row

        doc = SimpleDocTemplate(
            str(pdf_path), pagesize=A4,
            rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "TeacherTitle", parent=styles["Title"], fontName="Helvetica-Bold",
            fontSize=18, leading=22, alignment=TA_CENTER, spaceAfter=5,
        )
        sub_style = ParagraphStyle(
            "TeacherSub", parent=styles["Normal"], fontName="Helvetica",
            fontSize=9, leading=12, alignment=TA_CENTER, textColor=rl_colors.grey,
        )
        label_style = ParagraphStyle(
            "FieldLabel", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=9, leading=11,
        )
        value_style = ParagraphStyle(
            "FieldValue", parent=styles["Normal"], fontName="Helvetica", fontSize=9, leading=11,
        )

        def safe(v):
            text = str(v) if v not in (None, "") else "Not Provided"
            # Escape characters that reportlab Paragraph treats as markup.
            return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

        story = [
            Paragraph("COLLEGE DATABASE MANAGEMENT SYSTEM", title_style),
            Paragraph("TEACHER RECORD", sub_style),
            Spacer(1, 14),
        ]

        data = [
            [Paragraph("<b>Teacher ID</b>", label_style), Paragraph(safe(teacher_id), value_style),
             Paragraph("<b>Name</b>", label_style), Paragraph(safe(name), value_style)],
            [Paragraph("<b>Gender</b>", label_style), Paragraph(safe(gender), value_style),
             Paragraph("<b>Date of Birth</b>", label_style), Paragraph(safe(dob), value_style)],
            [Paragraph("<b>Subject</b>", label_style), Paragraph(safe(subject), value_style),
             Paragraph("<b>Department</b>", label_style), Paragraph(safe(department), value_style)],
            [Paragraph("<b>Qualification</b>", label_style), Paragraph(safe(qualification), value_style),
             Paragraph("<b>Mobile</b>", label_style), Paragraph(safe(mobile), value_style)],
            [Paragraph("<b>Email</b>", label_style), Paragraph(safe(email), value_style),
             Paragraph("<b>Aadhar No.</b>", label_style), Paragraph(safe(aadhar_no), value_style)],
            [Paragraph("<b>Address</b>", label_style), Paragraph(safe(address), value_style), "", ""],
        ]

        info_table = Table(data, colWidths=[78, 175, 78, 175])
        info_table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, rl_colors.HexColor("#BFC5D2")),
            ("BACKGROUND", (0, 0), (0, -1), rl_colors.HexColor("#EEF1F6")),
            ("BACKGROUND", (2, 0), (2, -1), rl_colors.HexColor("#EEF1F6")),
            ("SPAN", (1, 5), (3, 5)),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 18))

        image_cells = []
        for title, path in (("Teacher Photo", teacher_photo), ("Aadhar Photo", aadhar_photo)):
            cell = [Paragraph(f"<b>{title}</b>", label_style)]
            if path and os.path.exists(str(path)):
                try:
                    # Keep the original aspect ratio (no stretched photos).
                    iw, ih = ImageReader(str(path)).getSize()
                    scale = min(190 / iw, 125 / ih)
                    img = RLImage(str(path), width=iw * scale, height=ih * scale)
                    img.hAlign = "CENTER"
                    cell.append(Spacer(1, 4))
                    cell.append(img)
                except Exception:
                    cell.append(Paragraph("Not Available", value_style))
            else:
                cell.append(Paragraph("Not Available", value_style))
            image_cells.append(cell)

        photo_table = Table([[image_cells[0], image_cells[1]]], colWidths=[253, 253])
        photo_table.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.5, rl_colors.HexColor("#BFC5D2")),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, rl_colors.HexColor("#BFC5D2")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ]))
        story.append(photo_table)
        story.append(Spacer(1, 18))
        story.append(Paragraph(
            f"Generated from College Database Management System on {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            sub_style,
        ))

        doc.build(story)

    def _get_printers(self):
        """Installed printers + default printer (needs pywin32). Returns ([], '') when unavailable."""
        try:
            import win32print
            flags = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
            names = [p[2] for p in win32print.EnumPrinters(flags)]
            try:
                default = win32print.GetDefaultPrinter()
            except Exception:
                default = names[0] if names else ""
            return names, default
        except Exception:
            return [], ""

    def _print_teacher_record(self, row, parent=None):
        """Print dialog: choose printer + copies, then print this teacher's record."""
        parent = parent or self.operation_window
        printers, default = self._get_printers()

        dlg = tk.Toplevel(parent)
        dlg.title("Print Teacher Record")
        dlg.configure(bg=WHITE)
        dlg.resizable(False, False)
        dlg.transient(parent)

        tk.Label(
            dlg, text="PRINT TEACHER RECORD", font=(FONT, 12, "bold"),
            bg=HEADER, fg=WHITE, padx=20, pady=10,
        ).pack(fill="x")

        body = tk.Frame(dlg, bg=WHITE)
        body.pack(padx=24, pady=16)

        tk.Label(
            body, text=f"Teacher ID {row[0]}  -  {row[1] or ''}",
            font=(FONT, 10, "bold"), bg=WHITE, fg=TEXT,
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        printer_var = tk.StringVar(value=default if default in printers else (printers[0] if printers else ""))
        if printers:
            tk.Label(body, text="Select Printer", font=(FONT, 9, "bold"), bg=WHITE, fg=TEXT).grid(row=1, column=0, columnspan=2, sticky="w")
            ttk.Combobox(
                body, textvariable=printer_var, values=printers, state="readonly",
                style="Teacher.TCombobox", width=44,
            ).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(3, 12))
        else:
            tk.Label(
                body,
                text="Printer list is not available (pywin32 is not installed).\n"
                     "The record will be sent to the default printer as a PDF.\n\n"
                     "To choose a printer here, run:  pip install pywin32",
                font=(FONT, 9), bg=WHITE, fg=MUTED, justify="left",
            ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 12))

        tk.Label(body, text="Copies", font=(FONT, 9, "bold"), bg=WHITE, fg=TEXT).grid(row=3, column=0, sticky="w")
        copies_var = tk.StringVar(value="1")
        tk.Spinbox(
            body, from_=1, to=10, width=5, textvariable=copies_var, font=(FONT, 10),
        ).grid(row=3, column=1, sticky="w", padx=(10, 0))

        def do_print():
            try:
                copies = max(1, min(10, int(copies_var.get())))
            except ValueError:
                copies = 1
            printer = printer_var.get().strip()
            try:
                dlg.grab_release()
            except tk.TclError:
                pass
            dlg.destroy()
            self._send_to_printer(row, printer, copies, parent)

        buttons = tk.Frame(dlg, bg=WHITE)
        buttons.pack(pady=(0, 16))
        self._button(buttons, "🖨  PRINT", do_print, SUCCESS, 12).pack(side="left", padx=5)
        self._button(buttons, "CANCEL", dlg.destroy, SECONDARY, 10).pack(side="left", padx=5)

        dlg.update_idletasks()
        try:
            x = parent.winfo_rootx() + (parent.winfo_width() - dlg.winfo_width()) // 2
            y = parent.winfo_rooty() + max(20, (parent.winfo_height() - dlg.winfo_height()) // 3)
            dlg.geometry(f"+{max(0, x)}+{max(0, y)}")
        except tk.TclError:
            pass
        dlg.grab_set()

    def _send_to_printer(self, row, printer, copies, parent):
        if printer:
            try:
                for _ in range(copies):
                    self._gdi_print(row, printer)
                messagebox.showinfo("Print", f"Teacher record was sent to the printer:\n{printer}", parent=parent)
            except Exception as e:
                messagebox.showerror(
                    "Print Error",
                    f"Could not print using the selected printer.\n\n{e}\n\n"
                    "You can use SAVE AS PDF and print the PDF instead.",
                    parent=parent,
                )
            return
        self._print_via_pdf(row, parent)

    def _print_via_pdf(self, row, parent=None):
        """Fallback when pywin32 is missing: make a PDF and send it to the default printer."""
        if not self._reportlab_ready():
            return
        try:
            documents = Path.home() / "Documents"
            documents.mkdir(parents=True, exist_ok=True)
            pdf_path = documents / self._pdf_filename(row)
            self._build_teacher_pdf(row, pdf_path)

            printed = False
            try:
                if hasattr(os, "startfile"):
                    os.startfile(str(pdf_path), "print")
                    printed = True
            except Exception:
                printed = False

            if printed:
                messagebox.showinfo(
                    "Print",
                    "Teacher record PDF created successfully.\n\n"
                    "The print command was sent to the default printer.\n\n"
                    f"A copy is saved at:\n{pdf_path}",
                    parent=parent,
                )
            else:
                messagebox.showinfo(
                    "Print",
                    "Teacher record PDF created successfully.\n\n"
                    f"Saved at:\n{pdf_path}\n\n"
                    "Open the PDF and print it manually.",
                    parent=parent,
                )
        except Exception as e:
            messagebox.showerror("Print Error", f"Could not create the teacher record PDF.\n\n{e}", parent=parent)

    def _gdi_print(self, row, printer_name):
        """Print the teacher record straight to the chosen printer (Windows, needs pywin32)."""
        import win32ui
        import win32con
        try:
            from PIL import Image, ImageWin
        except ImportError:
            Image = None
            ImageWin = None

        (
            teacher_id, name, gender, dob, subject, department,
            qualification, mobile, email, address, aadhar_no,
            teacher_photo, aadhar_photo,
        ) = row

        hdc = win32ui.CreateDC()
        hdc.CreatePrinterDC(printer_name)
        started = False
        try:
            hdc.StartDoc(f"Teacher Record {teacher_id}")
            started = True
            hdc.StartPage()

            page_w = hdc.GetDeviceCaps(win32con.HORZRES)
            dpi_x = hdc.GetDeviceCaps(win32con.LOGPIXELSX)
            dpi_y = hdc.GetDeviceCaps(win32con.LOGPIXELSY)

            def px(inches):
                return int(inches * dpi_x)

            def py(inches):
                return int(inches * dpi_y)

            def make_font(points, bold=False):
                return win32ui.CreateFont({
                    "name": "Arial",
                    "height": -int(points * dpi_y / 72),
                    "weight": 700 if bold else 400,
                })

            # Keep every GDI object in a variable until printing is finished.
            f_title = make_font(18, True)
            f_sub = make_font(10)
            f_label = make_font(10, True)
            f_value = make_font(10)
            f_small = make_font(8)
            pen = win32ui.CreatePen(win32con.PS_SOLID, max(1, dpi_x // 150), 0x555555)
            hdc.SelectObject(pen)

            left = px(0.4)
            right = page_w - left
            width = right - left
            y = py(0.3)

            def centered(text, font, top):
                hdc.SelectObject(font)
                tw, th = hdc.GetTextExtent(text)
                hdc.TextOut(left + (width - tw) // 2, top, text)
                return th

            def line(x1, y1, x2, y2):
                hdc.MoveTo((x1, y1))
                hdc.LineTo((x2, y2))

            def wrap(text, max_w):
                lines, current = [], ""
                for word in text.split():
                    trial = (current + " " + word).strip()
                    if not current or hdc.GetTextExtent(trial)[0] <= max_w:
                        current = trial
                    else:
                        lines.append(current)
                        current = word
                if current:
                    lines.append(current)
                return lines or [""]

            # ---- Title ----
            y += centered("COLLEGE DATABASE MANAGEMENT SYSTEM", f_title, y) + py(0.05)
            y += centered("TEACHER RECORD", f_sub, y) + py(0.12)
            line(left, y, right, y)
            y += py(0.2)

            # ---- Information table ----
            fields = [
                ("Teacher ID", teacher_id), ("Name", name), ("Gender", gender),
                ("Date of Birth", dob), ("Subject", subject), ("Department", department),
                ("Qualification", qualification), ("Mobile No.", mobile), ("Email", email),
                ("Aadhar No.", aadhar_no), ("Address", address),
            ]
            label_w = px(1.7)
            pad = py(0.07)
            table_top = y
            line(left, y, right, y)
            for label, value in fields:
                text = str(value) if value not in (None, "") else "Not Provided"
                hdc.SelectObject(f_value)
                lines = wrap(text, width - label_w - px(0.25))
                line_h = hdc.GetTextExtent("Ag")[1]
                row_h = line_h * len(lines) + 2 * pad
                hdc.SelectObject(f_label)
                hdc.TextOut(left + px(0.1), y + pad, label)
                hdc.SelectObject(f_value)
                for i, part in enumerate(lines):
                    hdc.TextOut(left + label_w + px(0.1), y + pad + i * line_h, part)
                y += row_h
                line(left, y, right, y)
            line(left, table_top, left, y)
            line(right, table_top, right, y)
            line(left + label_w, table_top, left + label_w, y)

            # ---- Photos ----
            y += py(0.3)
            gap = px(0.3)
            box_w = (width - gap) // 2
            box_h = py(2.6)
            for index, (title, path) in enumerate((("Teacher Photo", teacher_photo), ("Aadhar Photo", aadhar_photo))):
                box_x = left + index * (box_w + gap)
                hdc.SelectObject(f_label)
                title_h = hdc.GetTextExtent(title)[1]
                hdc.TextOut(box_x, y, title)
                box_y = y + title_h + py(0.05)
                line(box_x, box_y, box_x + box_w, box_y)
                line(box_x, box_y + box_h, box_x + box_w, box_y + box_h)
                line(box_x, box_y, box_x, box_y + box_h)
                line(box_x + box_w, box_y, box_x + box_w, box_y + box_h)

                drawn = False
                if Image is not None and ImageWin is not None and path and os.path.isfile(str(path)):
                    try:
                        img = Image.open(str(path)).convert("RGB")
                        iw, ih = img.size
                        scale = min((box_w - px(0.2)) / iw, (box_h - py(0.2)) / ih)
                        dw, dh = int(iw * scale), int(ih * scale)
                        dx = box_x + (box_w - dw) // 2
                        dy = box_y + (box_h - dh) // 2
                        ImageWin.Dib(img).draw(hdc.GetHandleOutput(), (dx, dy, dx + dw, dy + dh))
                        drawn = True
                    except Exception:
                        drawn = False
                if not drawn:
                    hdc.SelectObject(f_value)
                    tw, th = hdc.GetTextExtent("Not Available")
                    hdc.TextOut(box_x + (box_w - tw) // 2, box_y + (box_h - th) // 2, "Not Available")

            y += title_h + py(0.05) + box_h + py(0.2)
            centered(
                f"Generated from College Database Management System on {datetime.now().strftime('%d-%m-%Y %H:%M')}",
                f_small, y,
            )

            hdc.EndPage()
            hdc.EndDoc()
        except Exception:
            if started:
                try:
                    hdc.AbortDoc()
                except Exception:
                    pass
            raise
        finally:
            try:
                hdc.DeleteDC()
            except Exception:
                pass

    def _save_teacher_pdf(self, row, parent=None):
        """Let the user choose where to save the teacher record PDF."""
        if not self._reportlab_ready():
            return
        try:
            pdf_path = filedialog.asksaveasfilename(
                parent=parent,
                title="Save Teacher Record",
                defaultextension=".pdf",
                initialfile=self._pdf_filename(row),
                filetypes=[("PDF files", "*.pdf")],
            )
            if not pdf_path:
                return
            self._build_teacher_pdf(row, pdf_path)
            messagebox.showinfo("Saved", f"Teacher record saved successfully.\n\n{pdf_path}", parent=parent)
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save the teacher record PDF.\n\n{e}", parent=parent)

    # =========================================================
    # DELETE WINDOW
    # =========================================================
    def open_delete_window(self):
        """Open Delete Teacher window in the same simple style as Delete Student."""
        win = tk.Toplevel(self.operation_window)
        self.open_windows.append(win)
        self._prepare_window(win, "Delete Teacher", "1000x600", (760, 500))
        self._header(win, "DELETE TEACHER", "Delete a teacher record using Teacher ID")

        card = tk.Frame(win, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill="x", padx=55, pady=(35, 0))

        content = tk.Frame(card, bg=WHITE)
        content.pack(fill="x", padx=35, pady=32)

        tk.Label(content, text="Teacher ID", font=(FONT, 11, "bold"), bg=WHITE, fg=TEXT).pack(anchor="center")

        teacher_id_var = tk.StringVar()
        vcmd = (win.register(lambda value: value == "" or value.isdigit()), "%P")
        entry = tk.Entry(
            content, textvariable=teacher_id_var, font=(FONT, 11), width=24,
            relief="solid", bd=1, validate="key", validatecommand=vcmd,
        )
        entry.pack(anchor="center", pady=(12, 7), ipady=5)

        tk.Label(
            content, text="Only numeric Teacher ID is allowed",
            font=(FONT, 8), bg=WHITE, fg=MUTED,
        ).pack(anchor="center")

        def delete_by_id():
            teacher_id = teacher_id_var.get().strip()

            if not teacher_id:
                messagebox.showwarning("Validation", "Please enter Teacher ID.", parent=win)
                entry.focus_set()
                return

            if not teacher_id.isdigit():
                messagebox.showwarning("Validation", "Teacher ID must contain numbers only.", parent=win)
                entry.focus_set()
                return

            teacher_id_int = int(teacher_id)
            if teacher_id_int <= 0:
                messagebox.showwarning("Validation", "Teacher ID must be greater than 0.", parent=win)
                entry.focus_set()
                return

            try:
                self.cursor.execute("SELECT name FROM teachers WHERE teacher_id=%s", (teacher_id_int,))
                row = self.cursor.fetchone()

                if not row:
                    messagebox.showwarning("Delete Teacher", f"Teacher ID {teacher_id_int} was not found.", parent=win)
                    return

                teacher_name = row[0] or "this teacher"
                confirm = messagebox.askyesno(
                    "Confirm Delete",
                    f"Are you sure you want to delete Teacher ID {teacher_id_int}\n({teacher_name})?",
                    parent=win,
                )
                if not confirm:
                    return

                self.cursor.execute("DELETE FROM teachers WHERE teacher_id=%s", (teacher_id_int,))
                self.conn.commit()

                messagebox.showinfo("Success", "Teacher deleted successfully.", parent=win)
                teacher_id_var.set("")
                entry.focus_set()

            except Exception as e:
                try:
                    self.conn.rollback()
                except Exception:
                    pass
                messagebox.showerror("Delete Error", str(e), parent=win)

        tk.Button(
            content, text="▣  DELETE TEACHER", command=delete_by_id,
            bg=DANGER, fg=WHITE, activebackground=DANGER_HOVER, activeforeground=WHITE,
            font=(FONT, 10, "bold"), relief="flat", bd=0, padx=24, pady=9, cursor="hand2",
        ).pack(anchor="center", pady=(20, 5))

        entry.bind("<Return>", lambda _e: delete_by_id())
        entry.focus_set()

    # =========================================================
    # DATABASE
    # =========================================================
    def create_teachers_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS teachers (
                teacher_id INT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                gender VARCHAR(20),
                dob VARCHAR(20),
                subject VARCHAR(100),
                department VARCHAR(100),
                qualification VARCHAR(150),
                mobile VARCHAR(20),
                email VARCHAR(100),
                address VARCHAR(255),
                teacher_photo VARCHAR(500),
                aadhar_no VARCHAR(12),
                aadhar_photo VARCHAR(500)
            )
        """)
        self.conn.commit()

        columns = {
            "gender": "VARCHAR(20)",
            "dob": "VARCHAR(20)",
            "subject": "VARCHAR(100)",
            "department": "VARCHAR(100)",
            "qualification": "VARCHAR(150)",
            "mobile": "VARCHAR(20)",
            "email": "VARCHAR(100)",
            "address": "VARCHAR(255)",
            "teacher_photo": "VARCHAR(500)",
            "aadhar_no": "VARCHAR(12)",
            "aadhar_photo": "VARCHAR(500)",
        }
        for name, dtype in columns.items():
            self.cursor.execute("SHOW COLUMNS FROM teachers LIKE %s", (name,))
            if not self.cursor.fetchone():
                self.cursor.execute(f"ALTER TABLE teachers ADD COLUMN {name} {dtype}")
        # Age and Description are intentionally no longer used by the GUI.
        # We leave old DB columns untouched so existing databases are safe.
        self.conn.commit()

    # =========================================================
    # TABLE UI
    # =========================================================
    def _make_table(self, parent, height=10, padx=18, pady=10):
        card = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
        card.pack(fill="both", expand=True, padx=padx, pady=pady)
        card.grid_rowconfigure(0, weight=1)
        card.grid_columnconfigure(0, weight=1)

        columns = TEACHER_COLUMNS
        headings = {
            "teacher_id": "Teacher ID", "name": "Name", "gender": "Gender",
            "dob": "DOB", "subject": "Subject", "department": "Department",
            "qualification": "Qualification", "mobile": "Mobile No.",
            "email": "Email", "address": "Address", "aadhar_no": "Aadhar No.",
            "teacher_photo": "Teacher Photo", "aadhar_photo": "Aadhar Photo",
        }
        widths = {
            "teacher_id": 85, "name": 125, "gender": 80, "dob": 105,
            "subject": 120, "department": 125, "qualification": 140,
            "mobile": 115, "email": 170, "address": 190,
            "aadhar_no": 125, "teacher_photo": 150, "aadhar_photo": 150,
        }

        table = ttk.Treeview(card, columns=columns, show="headings", style="Teacher.Treeview", height=height)
        for c in columns:
            table.heading(c, text=headings[c])
            table.column(c, width=widths[c], minwidth=70, anchor="center", stretch=False)

        vbar = ttk.Scrollbar(card, orient="vertical", command=table.yview)
        hbar = ttk.Scrollbar(card, orient="horizontal", command=table.xview)
        table.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)
        table.grid(row=0, column=0, sticky="nsew")
        vbar.grid(row=0, column=1, sticky="ns")
        hbar.grid(row=1, column=0, sticky="ew")
        tk.Frame(card, bg=BG, width=16, height=16).grid(row=1, column=1, sticky="nsew")
        return table

    def _open_photo_preview(self, title, path):
        """Open a large preview for one teacher/Aadhar photo."""
        if not path or str(path).strip() in {"", "Not Added"}:
            messagebox.showinfo("Photo", "This photo has not been added.")
            return
        photo_path = Path(str(path))
        if not photo_path.exists():
            messagebox.showwarning("Photo", "The saved photo file could not be found.")
            return

        preview = tk.Toplevel(self.operation_window)
        self.open_windows.append(preview)
        self._prepare_window(preview, title, "620x560", (500, 450))
        self._header(preview, title.upper(), "Photo preview")
        body = tk.Frame(preview, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=18)
        label = tk.Label(body, text="PHOTO", bg=WHITE, fg=MUTED, relief="solid", bd=1)
        label.pack(fill="both", expand=True, padx=8, pady=8)
        photo, message = self._load_tk_image(photo_path, 540, 410)
        if photo is not None:
            label.configure(image=photo, text="")
            label.image = photo
        else:
            label.configure(text=message)
        self._button(body, "✕  CLOSE", preview.destroy, DANGER, 11).pack(pady=(8, 2))

    def _open_both_photos(self, teacher_photo, aadhar_photo, teacher_id=""):
        """Show Teacher Photo and Aadhar Photo together."""
        preview = tk.Toplevel(self.operation_window)
        self.open_windows.append(preview)
        self._prepare_window(preview, "Teacher Photos", "900x610", (760, 520))
        self._header(preview, "TEACHER PHOTOS", f"Teacher ID: {teacher_id}")
        body = tk.Frame(preview, bg=BG)
        body.pack(fill="both", expand=True, padx=18, pady=18)
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        def photo_card(parent, title, path):
            card = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
            tk.Label(card, text=title, font=(FONT, 11, "bold"), bg=WHITE, fg=HEADER).pack(pady=(10, 5))
            # FIX: no fixed width/height on this label (it cropped the photo to a few pixels).
            label = tk.Label(card, text="PHOTO NOT ADDED", bg="#EAF0F7", fg=MUTED)
            label.pack(fill="both", expand=True, padx=10, pady=8)
            photo, message = self._load_tk_image(path, 360, 350)
            if photo is not None:
                label.configure(image=photo, text="")
                label.image = photo
            else:
                label.configure(text=message)
            return card

        photo_card(body, "TEACHER PHOTO", teacher_photo).grid(row=0, column=0, sticky="nsew", padx=7, pady=7)
        photo_card(body, "AADHAR PHOTO", aadhar_photo).grid(row=0, column=1, sticky="nsew", padx=7, pady=7)
        self._button(preview, "✕  CLOSE", preview.destroy, DANGER, 11).pack(pady=(0, 14))

    def _photo_click(self, table, event):
        """Click VIEW in either photo column to open that photo."""
        row_id = table.identify_row(event.y)
        column = table.identify_column(event.x)
        if not row_id:
            return
        paths = getattr(table, "photo_paths", {}).get(row_id, ("", ""))
        if column == "#12":
            self._open_photo_preview("Teacher Photo", paths[0])
        elif column == "#13":
            self._open_photo_preview("Aadhar Photo", paths[1])

    def _photo_double_click(self, table, event):
        """Double-click a record to view both stored photos."""
        row_id = table.identify_row(event.y)
        if not row_id:
            return
        values = table.item(row_id, "values")
        paths = getattr(table, "photo_paths", {}).get(row_id, ("", ""))
        if values:
            self._open_both_photos(paths[0], paths[1], values[0])

    def _bind_table_wheel(self, table):
        table.bind("<MouseWheel>", lambda e: self._table_wheel(table, e))
        table.bind("<Shift-MouseWheel>", lambda e: self._table_horizontal_wheel(table, e))

    @staticmethod
    def _table_wheel(table, event):
        try:
            table.yview_scroll(-int(event.delta / 120), "units")
        except tk.TclError:
            pass
        return "break"

    @staticmethod
    def _table_horizontal_wheel(table, event):
        try:
            table.xview_scroll(-int(event.delta / 120), "units")
        except tk.TclError:
            pass
        return "break"

    # =========================================================
    # DATA HELPERS
    # =========================================================
    def _clear_widgets(self, widgets, mode="add"):
        """Clear all fields.
        add    -> Teacher ID gets the next serial number
        update -> Teacher ID becomes empty + read-only (a teacher must be selected again)
        clear  -> Teacher ID becomes empty + editable
        """
        for key, widget in widgets.items():
            try:
                if key == "teacher_id":
                    continue
                if key == "teacher_preview":
                    widget.configure(image="", text="TEACHER\nPHOTO")
                    widget.image = None
                elif isinstance(widget, ttk.Combobox):
                    widget.set("")
                else:
                    widget.delete(0, tk.END)
            except tk.TclError:
                pass

        id_widget = widgets.get("teacher_id")
        if id_widget is None:
            return
        try:
            if mode == "add":
                self._set_teacher_id(id_widget, self._next_teacher_id())
            else:
                id_widget.configure(state="normal")
                id_widget.delete(0, tk.END)
                if mode == "update":
                    id_widget.configure(state="readonly")
        except tk.TclError:
            pass

    def _form_data(self, widgets, mode="add"):
        teacher_id = widgets["teacher_id"].get().strip()
        name = widgets["name"].get().strip()
        gender = widgets["gender"].get().strip()
        dob = widgets["dob"].get().strip()
        subject = widgets["subject"].get().strip()
        department = widgets["department"].get().strip()
        qualification = widgets["qualification"].get().strip()
        mobile = widgets["mobile"].get().strip()
        email = widgets["email"].get().strip()
        address = widgets["address"].get().strip()
        aadhar_no = widgets["aadhar_no"].get().strip()
        teacher_photo = widgets["teacher_photo"].get().strip()
        aadhar_photo = widgets["aadhar_photo"].get().strip()

        if not teacher_id:
            if mode == "update":
                messagebox.showwarning("Update Teacher", "Please select a teacher from the table first.")
            else:
                messagebox.showwarning("Validation", "Please enter Teacher ID.")
                widgets["teacher_id"].focus_set()
            return None
        if not teacher_id.isdigit():
            messagebox.showwarning("Validation", "Teacher ID must contain numbers only.")
            return None
        if not name:
            messagebox.showwarning("Validation", "Please enter Teacher Name.")
            widgets["name"].focus_set()
            return None
        if not dob:
            messagebox.showwarning("Validation", "Please select Teacher DOB.")
            widgets["dob"].focus_set()
            return None
        try:
            dob_date = datetime.strptime(dob, "%d-%m-%Y")
            if dob_date.date() >= datetime.now().date():
                messagebox.showwarning("Validation", "DOB must be a past date.")
                return None
        except ValueError:
            messagebox.showwarning("Validation", "DOB must be in DD-MM-YYYY format.")
            widgets["dob"].focus_set()
            return None
        if not department:
            messagebox.showwarning("Validation", "Please select Department.")
            widgets["department"].focus_set()
            return None
        if mobile:
            if not mobile.isdigit() or len(mobile) != 10 or mobile[0] not in "6789":
                messagebox.showwarning("Validation", "Mobile No. must be exactly 10 digits and start with 6, 7, 8 or 9.")
                widgets["mobile"].focus_set()
                return None
        if email and not re.fullmatch(r"[A-Za-z0-9._+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", email):
            messagebox.showwarning("Validation", "Please enter a valid Email address.")
            widgets["email"].focus_set()
            return None
        if aadhar_no:
            if not aadhar_no.isdigit() or len(aadhar_no) != 12:
                messagebox.showwarning("Validation", "Aadhar No. must contain exactly 12 digits.")
                widgets["aadhar_no"].focus_set()
                return None
        return {
            "teacher_id": int(teacher_id), "name": name, "gender": gender or None,
            "dob": dob, "subject": subject or None, "department": department,
            "qualification": qualification or None, "mobile": mobile or None,
            "email": email or None, "address": address or None,
            "aadhar_no": aadhar_no or None, "teacher_photo": teacher_photo or None,
            "aadhar_photo": aadhar_photo or None,
        }

    def _add_from_form(self, widgets, win):
        data = self._form_data(widgets, "add")
        if data is None:
            return
        teacher_id = data["teacher_id"]
        teacher_photo = self._save_photo(data["teacher_photo"], TEACHER_PHOTO_DIR, "teacher", teacher_id) if data["teacher_photo"] else None
        aadhar_photo = self._save_photo(data["aadhar_photo"], AADHAR_PHOTO_DIR, "aadhar", teacher_id) if data["aadhar_photo"] else None
        try:
            self.cursor.execute("""
                INSERT INTO teachers
                (teacher_id, name, gender, dob, subject, department, qualification,
                 mobile, email, address, teacher_photo, aadhar_no, aadhar_photo)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                data["teacher_id"], data["name"], data["gender"], data["dob"],
                data["subject"], data["department"], data["qualification"],
                data["mobile"], data["email"], data["address"],
                teacher_photo, data["aadhar_no"], aadhar_photo,
            ))
            self.conn.commit()
            messagebox.showinfo("Success", "Teacher added successfully.")
            win.destroy()
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Database Error", str(e))

    def _update_from_form(self, widgets, win, table):
        data = self._form_data(widgets, "update")
        if data is None:
            return
        teacher_id = data["teacher_id"]

        # NEW: ask for confirmation before changing the record.
        if not messagebox.askyesno(
            "Confirm Update",
            f"Do you want to update Teacher ID {teacher_id} ({data['name']})?",
            parent=win,
        ):
            return

        teacher_photo = self._save_photo(data["teacher_photo"], TEACHER_PHOTO_DIR, "teacher", teacher_id) if data["teacher_photo"] else None
        aadhar_photo = self._save_photo(data["aadhar_photo"], AADHAR_PHOTO_DIR, "aadhar", teacher_id) if data["aadhar_photo"] else None
        try:
            # Keep existing photos if no new photo was selected.
            if not teacher_photo or not aadhar_photo:
                self.cursor.execute("SELECT teacher_photo, aadhar_photo FROM teachers WHERE teacher_id=%s", (teacher_id,))
                old = self.cursor.fetchone()
                if old:
                    teacher_photo = teacher_photo or old[0]
                    aadhar_photo = aadhar_photo or old[1]
            self.cursor.execute("""
                UPDATE teachers SET
                    name=%s, gender=%s, dob=%s, subject=%s, department=%s,
                    qualification=%s, mobile=%s, email=%s, address=%s,
                    teacher_photo=%s, aadhar_no=%s, aadhar_photo=%s
                WHERE teacher_id=%s
            """, (
                data["name"], data["gender"], data["dob"], data["subject"],
                data["department"], data["qualification"], data["mobile"],
                data["email"], data["address"], teacher_photo,
                data["aadhar_no"], aadhar_photo, teacher_id,
            ))
            if self.cursor.rowcount == 0:
                # rowcount is 0 either when the ID does not exist or when nothing was changed.
                self.cursor.execute("SELECT 1 FROM teachers WHERE teacher_id=%s", (teacher_id,))
                if not self.cursor.fetchone():
                    messagebox.showwarning("Update", "Teacher ID not found.", parent=win)
                    return
            self.conn.commit()
            messagebox.showinfo("Success", "Teacher updated successfully.", parent=win)

            # Reset the form and refresh the table so the new data is visible immediately.
            self._clear_widgets(widgets, "update")
            if table is not None:
                table.selection_remove(*table.selection())
                self._load_into_table(table)
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Update Error", str(e), parent=win)

    def _select_into_form(self, table, widgets):
        """Fill the update form with the selected teacher (read from the DB, so values are exact)."""
        selection = table.selection()
        if not selection:
            return
        values = table.item(selection[0], "values")
        if not values:
            return

        row = self._fetch_teacher(values[0])
        if not row:
            return

        for key, value in zip(TEACHER_COLUMNS, row):
            widget = widgets.get(key)
            if widget is None:
                continue
            value = "" if value is None else str(value)
            if key == "teacher_id":
                self._set_teacher_id(widget, value)
            elif isinstance(widget, ttk.Combobox):
                widget.set(value)
            else:
                widget.delete(0, tk.END)
                widget.insert(0, value)

        # Show the saved teacher photo in the preview box.
        preview = widgets.get("teacher_preview")
        if preview is not None:
            self._show_photo_preview(preview, row[11])

    def _table_rows_sql(self, where="", params=()):
        self.cursor.execute(f"""
            SELECT teacher_id, name, gender, dob, subject, department,
                   qualification, mobile, email, address, aadhar_no,
                   CASE WHEN teacher_photo IS NULL OR teacher_photo='' THEN 'Not Added' ELSE '📷  VIEW' END,
                   CASE WHEN aadhar_photo IS NULL OR aadhar_photo='' THEN 'Not Added' ELSE '📷  VIEW' END,
                   teacher_photo, aadhar_photo
            FROM teachers
            {where}
            ORDER BY teacher_id
        """, params)
        return self.cursor.fetchall()

    def _fill_table(self, table, rows):
        table.delete(*table.get_children())
        table.photo_paths = {}
        for row in rows:
            # Last two values are hidden helper paths and are NOT shown in the table.
            display = ["" if v is None else v for v in row[:13]]
            teacher_photo = self._resolve_photo_path(row[13], "teacher", row[0])
            aadhar_photo = self._resolve_photo_path(row[14], "aadhar", row[0])
            display[11] = "📷  VIEW" if teacher_photo else "Not Added"
            display[12] = "📷  VIEW" if aadhar_photo else "Not Added"
            iid = table.insert("", "end", values=display)
            table.photo_paths[iid] = (teacher_photo, aadhar_photo)

    def _load_into_table(self, table):
        try:
            self._fill_table(table, self._table_rows_sql())
        except Exception as e:
            messagebox.showerror("Load Error", str(e))

    def _search_into_table(self, term, table, silent_empty=False):
        if not term:
            if not silent_empty:
                messagebox.showwarning("Search", "Please enter Teacher ID or Name to search.")
            return
        try:
            pattern = f"%{term}%"
            rows = self._table_rows_sql(
                """WHERE CAST(teacher_id AS CHAR) LIKE %s OR name LIKE %s
                      OR department LIKE %s OR subject LIKE %s""",
                (pattern, pattern, pattern, pattern),
            )
            self._fill_table(table, rows)
            if not rows:
                messagebox.showinfo("Search", "No teacher record found.")
        except Exception as e:
            messagebox.showerror("Search Error", str(e))

    # =========================================================
    # OPEN ACTIONS
    # =========================================================
    def open_add_window(self):
        return self._open_form("add")

    def open_update_window(self):
        return self._open_form("update")

    def open_clear_window(self):
        return self._open_form("clear")

    # =========================================================
    # CLOSE
    # =========================================================
    def close_window(self):
        for win in list(self.open_windows):
            try:
                if win.winfo_exists():
                    win.destroy()
            except tk.TclError:
                pass
        self.open_windows.clear()
        self.details_windows.clear()
        try:
            if self.cursor is not None:
                self.cursor.close()
        except Exception:
            pass
        try:
            if self.conn is not None:
                self.conn.close()
        except Exception:
            pass
        try:
            if self.operation_window is not None and self.operation_window.winfo_exists():
                self.operation_window.destroy()
        except tk.TclError:
            pass


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    TeacherSystem(root)
    root.mainloop()