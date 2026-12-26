from pathlib import Path
from tkinter import *
from tkinter import ttk, messagebox
import hashlib
import subprocess
import sys
import pymysql

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Sujeet@8077",  # SQL Password
    "database": "projectReal",
    "port": 3306,
}

SEARCH_PLACEHOLDER = "Search by email..."

BASE_DIR = Path(__file__).resolve().parent
LOGIN_CANDIDATES = [
    BASE_DIR / "02.py",
]

# Theme Palette (matches User Login Page)
BG_MAIN = "#0f172a"
BG_CARD = "#1f2937"
BG_INNER = "#111827"
BORDER_COLOR = "#374151"
TEXT_PRIMARY = "#f9fafb"
TEXT_SECONDARY = "#d1d5db"
TEXT_MUTED = "#9ca3af"
INPUT_BG = "#f9fafb"
INPUT_FG = "#111827"
BTN_GREEN = "#16a34a"
BTN_GREEN_HOVER = "#15803d"
BTN_BLUE = "#2563eb"
BTN_BLUE_HOVER = "#1d4ed8"
BTN_RED = "#dc2626"
BTN_RED_HOVER = "#b91c1c"
BTN_AMBER = "#d97706"
BTN_AMBER_HOVER = "#b45309"


def get_connection():
    return pymysql.connect(**DB_CONFIG)


def hash_password(raw_password: str) -> str:
    return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


def set_status(text: str, color: str = "#4ade80"):
    status_var.set(text)
    status_lbl.config(fg=color)


def populate_treeview(rows):
    for item in tv.get_children():
        tv.delete(item)

    for row in rows:
        email_key = str(row[4])
        tv.insert("", "end", iid=email_key, values=row)


def Display():
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT name, lastname, age, password, email, contact, gender
                FROM student
                ORDER BY created_at DESC, name ASC
                """
            )
            rows = cur.fetchall()

        populate_treeview(rows)
        set_status(f"Loaded {len(rows)} record(s) from projectReal.student", "#4ade80")

        if not rows:
            messagebox.showinfo("Info", "OOPS Record Not Found !")
    except pymysql.MySQLError as err:
        set_status("DB Error: Show failed", "#f87171")
        messagebox.showerror("Database Error", f"Cannot Show database:\n{err}")
    finally:
        if conn:
            conn.close()


def on_search_focus_in(event=None):
    if search_entry.get() == SEARCH_PLACEHOLDER:
        search_entry.delete(0, "end")
        search_entry.config(fg=INPUT_FG)


def on_search_focus_out(event=None):
    if not search_entry.get().strip():
        search_entry.delete(0, "end")
        search_entry.insert(0, SEARCH_PLACEHOLDER)
        search_entry.config(fg="#6b7280")


def get_search_email() -> str:
    val = search_entry.get().strip()
    return "" if val == SEARCH_PLACEHOLDER else val


def SearchByEmail():
    search_email = get_search_email()
    if not search_email:
        messagebox.showwarning("Search Required", "Enter Email for searching..")
        return

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT name, lastname, age, password, email, contact, gender
                FROM student
                WHERE email = %s
                """,
                (search_email,),
            )
            rows = cur.fetchall()

        populate_treeview(rows)

        if not rows:
            set_status(f"No match for: {search_email}", "#fbbf24")
            messagebox.showinfo("Not Found", f"'{search_email}' No record Found.")
            return

        first_iid = str(rows[0][4])
        tv.selection_set(first_iid)
        tv.focus(first_iid)
        set_status(f"Found 1 record: {search_email}", "#4ade80")
    except pymysql.MySQLError as err:
        set_status("DB Error: Search failed", "#f87171")
        messagebox.showerror("Database Error", f"Search fail ho gaya:\n{err}")
    finally:
        if conn:
            conn.close()


def DeleteRecord():
    selected = tv.selection()
    if not selected:
        messagebox.showwarning("Selection Required", "Select record from the table.")
        return

    selected_iid = selected[0]
    values = tv.item(selected_iid, "values")
    email_pk = values[4] if values and len(values) > 4 else selected_iid
    label = f"{values[0]} {values[1]} ({email_pk})" if values else email_pk

    confirm = messagebox.askyesno(
        "Confirm Delete",
        f"Do you want to delete this record permanently?\n\n{label}",
    )
    if not confirm:
        return

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("DELETE FROM student WHERE email = %s", (email_pk,))
            deleted = cur.rowcount
        conn.commit()

        if deleted > 0:
            tv.delete(selected_iid)
            if get_search_email().lower() == str(email_pk).lower():
                on_search_focus_out()
            set_status(f"Deleted: {email_pk}", "#4ade80")
            messagebox.showinfo("Deleted", "Successfully Deleted the record. ")
        else:
            messagebox.showwarning("Not Found", "Record not found.")
    except pymysql.MySQLError as err:
        if conn:
            conn.rollback()
        set_status("DB Error: Delete failed", "#f87171")
        messagebox.showerror("Database Error", f"Delete failed!\n{err}")
    finally:
        if conn:
            conn.close()


def toggle_password():
    if e4.cget("show") == "*":
        e4.config(show="")
        pwd_toggle_btn.config(text="Hide")
    else:
        e4.config(show="*")
        pwd_toggle_btn.config(text="Show")


def clear_form():
    e1.delete(0, "end")
    e2.delete(0, "end")
    e3.delete(0, "end")
    e4.delete(0, "end")
    e5.delete(0, "end")
    e6.delete(0, "end")
    cb.current(0)
    e1.focus_set()


def Insert():
    name = e1.get().strip()
    lastname = e2.get().strip()
    age_text = e3.get().strip()
    raw_password = e4.get()
    email = e5.get().strip()
    contact = e6.get().strip()
    gender = cb.get().strip()

    if not all([name, lastname, age_text, raw_password, email, contact]) or gender == "Select":
        messagebox.showwarning("Validation", "Fill all the given fields.")
        return

    try:
        age = int(age_text)
        if age <= 0 or age > 120:
            raise ValueError
    except ValueError:
        messagebox.showwarning("Validation", "Age should be a valid number.")
        return

    if not contact.isdigit() or len(contact) < 7:
        messagebox.showwarning("Validation", "Enter Numbers only.")
        return

    password_to_store = hash_password(raw_password)

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            sql = """
                INSERT INTO student (name, lastname, age, password, email, contact, gender)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cur.execute(sql, (name, lastname, age, password_to_store, email, contact, gender))
            inserted = cur.rowcount
        conn.commit()

        if inserted > 0:
            clear_form()
            set_status(f"Saved: {email}", "#4ade80")
            messagebox.showinfo("Result", "Record insert successfully")
        else:
            messagebox.showinfo("Result", "Not inserted")
    except pymysql.err.IntegrityError:
        if conn:
            conn.rollback()
        set_status("Duplicate Email rejected", "#fbbf24")
        messagebox.showwarning("Duplicate Email", "Email already registered.")
    except pymysql.MySQLError as err:
        if conn:
            conn.rollback()
        set_status("DB Error: Insert failed", "#f87171")
        messagebox.showerror("Database Error", f"Insert failed!\n{err}")
    finally:
        if conn:
            conn.close()


def open_login_page():
    target_script = next((p for p in LOGIN_CANDIDATES if p.exists()), None)
    if target_script is None:
        messagebox.showerror("File Not Found", "Login page file could'nt found.")
        return

    try:
        subprocess.Popen([sys.executable, str(target_script)], cwd=str(BASE_DIR))
        top.destroy()
    except Exception as err:
        messagebox.showerror("Redirect Error", f"Cannot open login Page.\n{err}")


# Main Window (Matches User Login size & dark background)
top = Tk()
top.geometry("1500x700")
top.title("Registration - projectReal")
top.configure(bg=BG_MAIN)

# Top Header Bar
header_frame = Frame(top, bg=BG_MAIN)
header_frame.pack(fill=X, padx=24, pady=(16, 8))

Label(
    header_frame,
    text="Registration",
    bg=BG_MAIN,
    fg=TEXT_PRIMARY,
    font=("Arial", 26, "bold"),
).pack(side=LEFT)

status_var = StringVar(value=f"Target DB: {DB_CONFIG['database']}.student")
status_lbl = Label(
    header_frame,
    textvariable=status_var,
    bg=BG_MAIN,
    fg="#fbbf24",
    font=("Arial", 11, "bold"),
)
status_lbl.pack(side=LEFT, padx=(24, 0), pady=(10, 0))

Button(
    header_frame,
    text="Go to Login",
    font=("Arial", 11, "bold"),
    bg=BTN_AMBER,
    fg="white",
    activebackground=BTN_AMBER_HOVER,
    activeforeground="white",
    relief=FLAT,
    padx=14,
    pady=6,
    cursor="hand2",
    command=open_login_page,
).pack(side=RIGHT, pady=(4, 0))

# Main Two-Column Content Area
content = Frame(top, bg=BG_MAIN)
content.pack(fill=BOTH, expand=True, padx=24, pady=(4, 20))

# Left Card: Registration Form
form_card = Frame(
    content,
    bg=BG_CARD,
    padx=24,
    pady=20,
    highlightbackground=BORDER_COLOR,
    highlightthickness=1,
)
form_card.pack(side=LEFT, fill=BOTH, padx=(0, 12), ipadx=12)
form_card.config(width=540)
form_card.pack_propagate(False)

Label(
    form_card,
    text="Student Details",
    bg=BG_CARD,
    fg=TEXT_PRIMARY,
    font=("Arial", 18, "bold"),
    anchor="w",
).pack(fill=X, pady=(0, 14))

fields_grid = Frame(form_card, bg=BG_CARD)
fields_grid.pack(fill=X)

def add_field_row(row_idx, label_text, is_password=False):
    Label(
        fields_grid,
        text=label_text,
        bg=BG_CARD,
        fg=TEXT_SECONDARY,
        font=("Arial", 12, "bold"),
        anchor="w",
        width=12,
    ).grid(row=row_idx, column=0, sticky=W, pady=7)

    if is_password:
        wrap = Frame(fields_grid, bg=BG_CARD)
        wrap.grid(row=row_idx, column=1, sticky=EW, pady=7)
        entry = Entry(
            wrap,
            font=("Arial", 12),
            show="*",
            bg=INPUT_BG,
            fg=INPUT_FG,
            relief=FLAT,
        )
        entry.pack(side=LEFT, fill=X, expand=True, ipady=5)
        btn = Button(
            wrap,
            text="Show",
            font=("Arial", 10, "bold"),
            bg=BORDER_COLOR,
            fg=TEXT_PRIMARY,
            activebackground="#4b5563",
            activeforeground=TEXT_PRIMARY,
            relief=FLAT,
            padx=10,
            cursor="hand2",
            command=toggle_password,
        )
        btn.pack(side=LEFT, padx=(6, 0), ipady=4)
        return entry, btn

    entry = Entry(
        fields_grid,
        font=("Arial", 12),
        bg=INPUT_BG,
        fg=INPUT_FG,
        relief=FLAT,
    )
    entry.grid(row=row_idx, column=1, sticky=EW, pady=7, ipady=5)
    return entry

fields_grid.columnconfigure(1, weight=1)

e1 = add_field_row(0, "Name")
e2 = add_field_row(1, "Lastname")
e3 = add_field_row(2, "Age")
e4, pwd_toggle_btn = add_field_row(3, "Password", is_password=True)
e5 = add_field_row(4, "Email")
e6 = add_field_row(5, "Contact")

Label(
    fields_grid,
    text="Gender",
    bg=BG_CARD,
    fg=TEXT_SECONDARY,
    font=("Arial", 12, "bold"),
    anchor="w",
    width=12,
).grid(row=6, column=0, sticky=W, pady=7)

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Dark.TCombobox",
    fieldbackground=INPUT_BG,
    background=BORDER_COLOR,
    foreground=INPUT_FG,
    arrowcolor=INPUT_FG,
    bordercolor=BORDER_COLOR,
    padding=5,
)

gender_options = ["Select", "Male", "Female", "Other"]
cb = ttk.Combobox(
    fields_grid,
    values=gender_options,
    font=("Arial", 12),
    state="readonly",
    style="Dark.TCombobox",
)
cb.grid(row=6, column=1, sticky=EW, pady=7)
cb.current(0)

# Action Buttons Row: Submit | show | Delete
btn_row = Frame(form_card, bg=BG_CARD)
btn_row.pack(fill=X, pady=(22, 0))

Button(
    btn_row,
    text="Submit",
    font=("Arial", 12, "bold"),
    bg=BTN_GREEN,
    fg="white",
    activebackground=BTN_GREEN_HOVER,
    activeforeground="white",
    relief=FLAT,
    padx=18,
    pady=8,
    cursor="hand2",
    command=Insert,
).pack(side=LEFT, expand=True, fill=X, padx=(0, 6))

Button(
    btn_row,
    text="show",
    font=("Arial", 12, "bold"),
    bg=BTN_BLUE,
    fg="white",
    activebackground=BTN_BLUE_HOVER,
    activeforeground="white",
    relief=FLAT,
    padx=18,
    pady=8,
    cursor="hand2",
    command=Display,
).pack(side=LEFT, expand=True, fill=X, padx=6)

Button(
    btn_row,
    text="Delete",
    font=("Arial", 12, "bold"),
    bg=BTN_RED,
    fg="white",
    activebackground=BTN_RED_HOVER,
    activeforeground="white",
    relief=FLAT,
    padx=18,
    pady=8,
    cursor="hand2",
    command=DeleteRecord,
).pack(side=LEFT, expand=True, fill=X, padx=(6, 0))

# Right Card: Single Attached Search Bar + Dark Styled Treeview
right_card = Frame(
    content,
    bg=BG_CARD,
    padx=20,
    pady=20,
    highlightbackground=BORDER_COLOR,
    highlightthickness=1,
)
right_card.pack(side=LEFT, fill=BOTH, expand=True, padx=(12, 0))

# Single attached Search Container (no "Email" label outside)
search_container = Frame(
    right_card,
    bg=INPUT_BG,
    highlightbackground=BTN_GREEN,
    highlightthickness=2,
    height=42,
)
search_container.pack(fill=X, pady=(0, 14))
search_container.pack_propagate(False)

search_entry = Entry(
    search_container,
    font=("Arial", 13),
    bd=0,
    relief=FLAT,
    fg="#6b7280",
    bg=INPUT_BG,
)
search_entry.insert(0, SEARCH_PLACEHOLDER)
search_entry.pack(side=LEFT, fill=BOTH, expand=True, padx=(12, 0), pady=6)
search_entry.bind("<FocusIn>", on_search_focus_in)
search_entry.bind("<FocusOut>", on_search_focus_out)
search_entry.bind("<Return>", lambda event: SearchByEmail())

Button(
    search_container,
    text="Search",
    bg=BTN_GREEN,
    fg="white",
    activebackground=BTN_GREEN_HOVER,
    activeforeground="white",
    font=("Arial", 12, "bold"),
    bd=0,
    relief=FLAT,
    padx=20,
    cursor="hand2",
    command=SearchByEmail,
).pack(side=RIGHT, fill=Y)

# Treeview Dark Theme
style.configure(
    "Dark.Treeview",
    background=BG_INNER,
    foreground=TEXT_PRIMARY,
    fieldbackground=BG_INNER,
    bordercolor=BORDER_COLOR,
    rowheight=28,
    font=("Arial", 10),
)
style.configure(
    "Dark.Treeview.Heading",
    background="#1e293b",
    foreground=TEXT_PRIMARY,
    bordercolor=BORDER_COLOR,
    relief=FLAT,
    font=("Arial", 10, "bold"),
)
style.map(
    "Dark.Treeview",
    background=[("selected", BTN_GREEN)],
    foreground=[("selected", "white")],
)

table_wrap = Frame(right_card, bg=BG_INNER)
table_wrap.pack(fill=BOTH, expand=True)

tv = ttk.Treeview(table_wrap, style="Dark.Treeview", selectmode="browse")
tv["columns"] = ("Name", "Lastname", "Age", "Password", "Email", "Contact", "Gender")
tv.column("#0", width=0, stretch=NO)

col_widths = {
    "Name": 100,
    "Lastname": 100,
    "Age": 65,
    "Password": 130,
    "Email": 185,
    "Contact": 115,
    "Gender": 85,
}
for col_name, width in col_widths.items():
    tv.column(col_name, anchor=CENTER, width=width, minwidth=65)
    tv.heading(col_name, text=col_name, anchor=CENTER)

y_scroll = ttk.Scrollbar(table_wrap, orient=VERTICAL, command=tv.yview)
x_scroll = ttk.Scrollbar(table_wrap, orient=HORIZONTAL, command=tv.xview)
tv.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

y_scroll.pack(side=RIGHT, fill=Y)
x_scroll.pack(side=BOTTOM, fill=X)
tv.pack(side=LEFT, fill=BOTH, expand=True)

e1.focus_set()
top.mainloop()