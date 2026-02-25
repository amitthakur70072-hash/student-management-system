"""Flask powered dashboard for the Student Management System."""

from flask import Flask, flash, redirect, render_template, request, url_for
import sqlite3

DB_NAME = "students.db"

app = Flask(__name__)
app.secret_key = "dev-only-secret-key"


def get_conn():
    """Return a connection that yields dict-like rows."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the students table if it does not yet exist."""
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                roll INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                marks REAL NOT NULL
            )
            """
        )


def fetch_all_students():
    with get_conn() as conn:
        cur = conn.execute("SELECT roll, name, marks FROM students ORDER BY roll")
        return cur.fetchall()


def calculate_stats():
    avg_marks = None
    topper = None
    with get_conn() as conn:
        marks = [row["marks"] for row in conn.execute("SELECT marks FROM students")]
        if marks:
            avg_marks = sum(marks) / len(marks)
        rows = conn.execute("SELECT roll, name, marks FROM students").fetchall()
        if rows:
            topper = max(rows, key=lambda r: r["marks"])
    return avg_marks, topper


@app.before_first_request
def ensure_db():
    init_db()


@app.route("/")
def dashboard():
    students = fetch_all_students()
    avg_marks, topper = calculate_stats()
    search_roll = request.args.get("search_roll", type=int)
    search_result = None

    if search_roll is not None:
        with get_conn() as conn:
            cur = conn.execute(
                "SELECT roll, name, marks FROM students WHERE roll = ?", (search_roll,)
            )
            row = cur.fetchone()
            search_result = dict(row) if row else None

    return render_template(
        "dashboard.html",
        students=students,
        avg_marks=avg_marks,
        topper=topper,
        search_roll=search_roll,
        search_result=search_result,
    )


def sanitize_marks(value):
    if value < 0 or value > 100:
        raise ValueError("Marks must be between 0 and 100.")
    return value


@app.route("/add", methods=["POST"])
def add_student():
    try:
        roll = int(request.form["roll"])
        name = request.form["name"].strip()
        marks = float(request.form["marks"])
        sanitize_marks(marks)

        if not name:
            flash("Name cannot be empty.", "danger")
            return redirect(url_for("dashboard"))

        with get_conn() as conn:
            conn.execute(
                "INSERT INTO students (roll, name, marks) VALUES (?, ?, ?)",
                (roll, name, marks),
            )
        flash("Student added successfully.", "success")
    except sqlite3.IntegrityError:
        flash("Roll number already exists. Try a unique roll number.", "danger")
    except ValueError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("dashboard"))


@app.route("/update", methods=["POST"])
def update_marks():
    try:
        roll = int(request.form["roll"])
        marks = float(request.form["marks"])
        sanitize_marks(marks)

        with get_conn() as conn:
            cur = conn.execute(
                "UPDATE students SET marks = ? WHERE roll = ?", (marks, roll)
            )
            if cur.rowcount == 0:
                flash("No student found with that roll number.", "warning")
            else:
                flash("Marks updated successfully.", "success")
    except ValueError as exc:
        flash(str(exc), "danger")
    return redirect(url_for("dashboard"))


@app.route("/delete", methods=["POST"])
def delete_student():
    try:
        roll = int(request.form["roll"])
        with get_conn() as conn:
            cur = conn.execute("DELETE FROM students WHERE roll = ?", (roll,))
            if cur.rowcount == 0:
                flash("No student found with that roll number.", "warning")
            else:
                flash("Student removed.", "success")
    except ValueError:
        flash("Please enter a valid roll number.", "danger")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
