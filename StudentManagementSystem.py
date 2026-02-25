# Student Management System with SQLite Backend
# --------------------------------------------
# Features:
# Add Student, View Students, Search, Update Marks, Delete Student
# Calculate Average Marks (lambda), Find Highest Marks (lambda + max)
# Data persists in SQLite database (students.db)

import sqlite3

DB_NAME = "students.db"


# -------------------- DB Setup --------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            roll INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            marks REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def get_conn():
    return sqlite3.connect(DB_NAME)

# -------------------- CRUD Operations --------------------
# 1️⃣ Add Student
def add_student():
    try:
        roll = int(input("Enter roll number: "))
        name = input("Enter name: ").strip()
        marks = float(input("Enter marks (0-100): "))

        if not name:
            print("❌ Name cannot be empty")
            return
        if marks < 0 or marks > 100:
            print("❌ Marks must be between 0 and 100")
            return

        conn = get_conn()
        cur = conn.cursor()
        cur.execute("INSERT INTO students (roll, name, marks) VALUES (?, ?, ?)", (roll, name, marks))
        conn.commit()
        conn.close()
        print("✅ Student added successfully!")

    except sqlite3.IntegrityError:
        print("❌ Roll number already exists!")
    except ValueError:
        print("❌ Invalid input! Enter numbers correctly.")

# 2️⃣ View All Students
def view_students():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT roll, name, marks FROM students ORDER BY roll")
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("⚠️ No students found.")
        return

    print("\nRoll\tName\t\tMarks")
    print("-" * 30)
    for r in rows:
        print(f"{r[0]}\t{r[1]:<12}\t{r[2]}")

# 3️⃣ Search Student
def search_student():
    try:
        roll = int(input("Enter roll number to search: "))
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT roll, name, marks FROM students WHERE roll = ?", (roll,))
        row = cur.fetchone()
        conn.close()

        if row:
            print(f"✅ Found → Roll: {row[0]}, Name: {row[1]}, Marks: {row[2]}")
        else:
            print("❌ Student not found.")
    except ValueError:
        print("❌ Invalid roll number.")

# 4️⃣ Update Marks
def update_marks():
    try:
        roll = int(input("Enter roll number to update: "))
        new_marks = float(input("Enter new marks (0-100): "))

        if new_marks < 0 or new_marks > 100:
            print("❌ Marks must be between 0 and 100")
            return

        conn = get_conn()
        cur = conn.cursor()
        cur.execute("UPDATE students SET marks = ? WHERE roll = ?", (new_marks, roll))
        conn.commit()

        if cur.rowcount == 0:
            print("❌ Student not found.")
        else:
            print("✅ Marks updated successfully!")
        conn.close()

    except ValueError:
        print("❌ Invalid input!")

# 5️⃣ Delete Student
def delete_student():
    try:
        roll = int(input("Enter roll number to delete: "))
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("DELETE FROM students WHERE roll = ?", (roll,))
        conn.commit()

        if cur.rowcount == 0:
            print("❌ Student not found.")
        else:
            print("✅ Student deleted successfully!")
        conn.close()

    except ValueError:
        print("❌ Invalid roll number.")

# 6️⃣ Calculate Average Marks (lambda)
def average_marks():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT marks FROM students")
    marks = [row[0] for row in cur.fetchall()]
    conn.close()

    if not marks:
        print("⚠️ No students available.")
        return

    avg = (lambda x: sum(x) / len(x))(marks)
    print(f"📊 Average Marks: {avg:.2f}")

# 7️⃣ Highest Marks (lambda + max)
def highest_marks():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT roll, name, marks FROM students")
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("⚠️ No students available.")
        return

    topper = max(rows, key=lambda x: x[2])
    print(f"🏆 Topper → Roll: {topper[0]}, Name: {topper[1]}, Marks: {topper[2]}")

# -------------------- Main Menu --------------------
def main_menu():
    init_db()  # Ensure DB + table exists

    while True:
        print("\n====== Student Management System (DB Backend) ======")
        print("1. Add Student")
        print("2. View All Students")
        print("3. Search Student by Roll No")
        print("4. Update Student Marks")
        print("5. Delete Student")
        print("6. Calculate Average Marks")
        print("7. Display Highest Scoring Student")
        print("8. Exit")

        choice = input("Enter your choice (1-8): ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            update_marks()
        elif choice == "5":
            delete_student()
        elif choice == "6":
            average_marks()
        elif choice == "7":
            highest_marks()
        elif choice == "8":
            print("👋 Exiting... Bye!")
            break
        else:
            print("❌ Invalid choice! Enter 1-8.")

# -------------------- Run App --------------------
if __name__ == "__main__":
    main_menu()