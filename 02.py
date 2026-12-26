from datetime import datetime
from pathlib import Path
from tkinter import *
from tkinter import messagebox
import hashlib
import hmac
import subprocess
import sys
import pymysql

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Sujeet@8077",  
    "database": "projectReal",
    "port": 3306,
}

BASE_DIR = Path(__file__).resolve().parent
REGISTRATION_CANDIDATES = [
    BASE_DIR / "01.py",
]


def get_connection():
    return pymysql.connect(**DB_CONFIG)


def hash_password(raw_password: str) -> str:
    return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


def verify_password(entered_password: str, stored_password: str) -> bool:
    stored = (stored_password or "").strip()
    entered_hash = hash_password(entered_password)

    if len(stored) == 64 and all(c in "0123456789abcdefABCDEF" for c in stored):
        return hmac.compare_digest(entered_hash, stored.lower())

    return hmac.compare_digest(entered_password, stored)


def log_result(message: str):
    now = datetime.now().strftime("%H:%M:%S")
    log_box.config(state=NORMAL)
    log_box.insert(END, f"[{now}] {message}\n")
    log_box.see(END)
    log_box.config(state=DISABLED)


def clear_login_inputs():
    email_entry.delete(0, "end")
    password_entry.delete(0, "end")
    email_entry.focus_set()


def open_signup_page():
    target_script = next((p for p in REGISTRATION_CANDIDATES if p.exists()), None)
    if target_script is None:
        messagebox.showerror(
            "File Not Found",
            "Registration page file nahi mili.\nExpected: registrationform.py ya Mukulregistrationform.py",
        )
        return

    try:
        subprocess.Popen([sys.executable, str(target_script)], cwd=str(BASE_DIR))
        log_result(f"Redirected to Sign Up: {target_script.name}")
        root.destroy()
    except Exception as err:
        messagebox.showerror("Redirect Error", f"Registration page open nahi ho paya:\n{err}")


def test_db_connection():
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM student")
            count = cur.fetchone()[0]
        db_status_var.set(f"Connected: {DB_CONFIG['database']}.student ({count} users)")
        db_status_lbl.config(fg="#4ade80")
        log_result(f"DB Test PASS: {count} records found in student.")
        messagebox.showinfo("DB Connected", f"Database connected!\nUsers in student table: {count}")
    except pymysql.MySQLError as err:
        db_status_var.set("DB Error: Connection failed")
        db_status_lbl.config(fg="#f87171")
        log_result(f"DB Test FAIL: {err}")
        messagebox.showerror("Database Error", f"Database se connect nahi ho paya:\n{err}")
    finally:
        if conn:
            conn.close()


def toggle_password():
    if password_entry.cget("show") == "*":
        password_entry.config(show="")
        toggle_btn.config(text="Hide")
    else:
        password_entry.config(show="*")
        toggle_btn.config(text="Show")


def login_user():
    email = email_entry.get().strip()
    password = password_entry.get()

    clear_login_inputs()

    if not email or not password:
        log_result("FAIL: Email ya password khali hai.")
        messagebox.showwarning("Missing Details", "कृपया Email और Password दोनों डालें।")
        return

    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(
                "SELECT name, lastname, email, password FROM student WHERE email = %s",
                (email,),
            )
            row = cur.fetchone()

        db_status_var.set(f"Connected: {DB_CONFIG['database']}.student")
        db_status_lbl.config(fg="#4ade80")

        if not row:
            log_result(f"FAIL: Email not found -> {email}")
            messagebox.showerror("Login Failed", "Email not found in database.")
            return

        name, lastname, db_email, db_password = row
        if verify_password(password, db_password):
            log_result(f"PASS: Logged in -> {db_email}")
            messagebox.showinfo(
                "Login Successful",
                f"Welcome, you have successfully logged in!\n({name} {lastname} - {db_email})",
            )
        else:
            log_result(f"FAIL: Wrong password -> {email}")
            messagebox.showerror("Login Failed", "You have entered a wrong password.")

    except pymysql.MySQLError as err:
        db_status_var.set("DB Error: Connection failed")
        db_status_lbl.config(fg="#f87171")
        log_result(f"DB ERROR: {err}")
        messagebox.showerror("Database Error", f"Database se connect nahi ho paya:\n{err}")
    finally:
        if conn:
            conn.close()


# Normal Window (Registration form jaisa size)
root = Tk()
root.title("User Login - projectReal")
root.geometry("1500x700")
root.configure(bg="#0f172a")

# Centered Login Card
card = Frame(
    root,
    bg="#1f2937",
    padx=28,
    pady=22,
    highlightbackground="#374151",
    highlightthickness=1,
)
card.place(relx=0.5, rely=0.5, anchor=CENTER, width=560, height=540)

Label(
    card,
    text="User Login",
    bg="#1f2937",
    fg="#f9fafb",
    font=("Arial", 24, "bold"),
).pack(pady=(0, 4))

# DB Status + Test DB Button
status_row = Frame(card, bg="#1f2937")
status_row.pack(fill=X, pady=(0, 16))

db_status_var = StringVar(value=f"Target DB: {DB_CONFIG['database']}.student (Not tested yet)")
db_status_lbl = Label(
    status_row,
    textvariable=db_status_var,
    bg="#1f2937",
    fg="#fbbf24",
    font=("Arial", 10, "bold"),
    anchor="w",
)
db_status_lbl.pack(side=LEFT, fill=X, expand=True)

Button(
    status_row,
    text="Test DB",
    font=("Arial", 9, "bold"),
    bg="#2563eb",
    fg="white",
    relief=FLAT,
    padx=10,
    pady=3,
    cursor="hand2",
    command=test_db_connection,
).pack(side=RIGHT)

# Email Input
Label(
    card,
    text="Email",
    bg="#1f2937",
    fg="#d1d5db",
    font=("Arial", 12, "bold"),
    anchor="w",
).pack(fill=X)

email_entry = Entry(
    card,
    font=("Arial", 13),
    bg="#f9fafb",
    fg="#111827",
    relief=FLAT,
)
email_entry.pack(fill=X, ipady=7, pady=(4, 14))
email_entry.focus_set()

# Password Input + Show/Hide
Label(
    card,
    text="Password",
    bg="#1f2937",
    fg="#d1d5db",
    font=("Arial", 12, "bold"),
    anchor="w",
).pack(fill=X)

pwd_row = Frame(card, bg="#1f2937")
pwd_row.pack(fill=X, pady=(4, 18))

password_entry = Entry(
    pwd_row,
    font=("Arial", 13),
    show="*",
    bg="#f9fafb",
    fg="#111827",
    relief=FLAT,
)
password_entry.pack(side=LEFT, fill=X, expand=True, ipady=7)

toggle_btn = Button(
    pwd_row,
    text="Show",
    font=("Arial", 10, "bold"),
    bg="#374151",
    fg="#f9fafb",
    relief=FLAT,
    padx=12,
    cursor="hand2",
    command=toggle_password,
)
toggle_btn.pack(side=LEFT, padx=(8, 0), ipady=6)

# Action Buttons (Login / Submit + Sign Up)
btn_row = Frame(card, bg="#1f2937")
btn_row.pack(fill=X, pady=(0, 16))

login_btn = Button(
    btn_row,
    text="Login / Submit",
    font=("Arial", 13, "bold"),
    bg="#16a34a",
    fg="white",
    activebackground="#15803d",
    activeforeground="white",
    relief=FLAT,
    cursor="hand2",
    command=login_user,
)
login_btn.pack(side=LEFT, fill=X, expand=True, ipady=8)

signup_btn = Button(
    btn_row,
    text="Sign Up",
    font=("Arial", 12, "bold"),
    bg="#d97706",
    fg="white",
    activebackground="#b45309",
    activeforeground="white",
    relief=FLAT,
    padx=18,
    cursor="hand2",
    command=open_signup_page,
)
signup_btn.pack(side=LEFT, padx=(10, 0), ipady=8)

# Test / Attempt Log Box
Label(
    card,
    text="Test / Activity Log",
    bg="#1f2937",
    fg="#9ca3af",
    font=("Arial", 10, "bold"),
    anchor="w",
).pack(fill=X, pady=(0, 4))

log_box = Text(
    card,
    height=6,
    bg="#0f172a",
    fg="#e5e7eb",
    font=("Consolas", 10),
    relief=FLAT,
    state=DISABLED,
)
log_box.pack(fill=BOTH, expand=True)

email_entry.bind("<Return>", lambda event: password_entry.focus_set())
password_entry.bind("<Return>", lambda event: login_user())

root.mainloop()