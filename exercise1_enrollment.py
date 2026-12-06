"""SQLite-backed many-to-many student course enrollment CLI."""
import sqlite3
import sys
from pathlib import Path

DB = Path(__file__).with_name("enrollment.db")
COURSES = [
    ("Python Programming",),
    ("Database Systems",),
    ("Web Development",),
    ("Data Structures",),
    ("Computer Networks",),
]
STUDENTS = [
    "SANTARIN", "Ana Reyes", "Ben Santos", "Carla Cruz", "Daniel Lim",
    "Ella Garcia", "Francis Tan", "Grace Lee", "Henry Ramos", "Ivy Flores",
]
ENROLLMENTS = [
    (1, 1), (1, 2), (2, 1), (2, 3), (3, 2), (3, 4), (4, 1), (4, 5),
    (5, 2), (5, 3), (6, 1), (6, 4), (7, 3), (8, 2), (9, 5), (10, 4),
]


def connect():
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(
        """CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS enrollments (
            student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
            course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
            PRIMARY KEY (student_id, course_id)
        );"""
    )
    with conn:
        conn.executemany("INSERT OR IGNORE INTO students(full_name) VALUES (?)",
                         [(name,) for name in STUDENTS])
        conn.executemany("INSERT OR IGNORE INTO courses(course_name) VALUES (?)", COURSES)
        conn.executemany("INSERT OR IGNORE INTO enrollments(student_id, course_id) VALUES (?, ?)",
                         ENROLLMENTS)
    return conn


def enroll(conn, student_id, course_id):
    try:
        with conn:
            conn.execute(
                "INSERT INTO enrollments(student_id, course_id) VALUES (?, ?)",
                (student_id, course_id),
            )
        print("Enrollment saved.")
        return True
    except sqlite3.IntegrityError:
        print("Warning: duplicate enrollment or invalid student/course ID.")
        return False


def courses_for_student(conn, student_id):
    return conn.execute(
        """SELECT c.id, c.course_name
           FROM courses c JOIN enrollments e ON e.course_id=c.id
           WHERE e.student_id=? ORDER BY c.id""",
        (student_id,),
    ).fetchall()


def students_for_course(conn, course_id):
    return conn.execute(
        """SELECT s.id, s.full_name
           FROM students s JOIN enrollments e ON e.student_id=s.id
           WHERE e.course_id=? ORDER BY s.full_name""",
        (course_id,),
    ).fetchall()


def demo(conn):
    print("Course Enrollment Tracker")
    print("Students seeded:", conn.execute("SELECT COUNT(*) FROM students").fetchone()[0])
    print("Courses seeded:", conn.execute("SELECT COUNT(*) FROM courses").fetchone()[0])
    print("Enrollment records:", conn.execute("SELECT COUNT(*) FROM enrollments").fetchone()[0])
    enroll(conn, 1, 1)
    print("Courses for SANTARIN:", courses_for_student(conn, 1))
    print("Students in course 1:", students_for_course(conn, 1))


def main():
    conn = connect()
    try:
        if "--demo" in sys.argv:
            demo(conn)
            return
        while True:
            print("\n1 Register student  2 Enroll student  3 List student's courses")
            print("4 List course students  5 Quit")
            choice = input("Choice: ").strip()
            if choice == "1":
                name = input("Full name: ").strip()
                if not name:
                    print("Name is required.")
                    continue
                try:
                    with conn:
                        conn.execute("INSERT INTO students(full_name) VALUES (?)", (name,))
                    print("Student registered.")
                except sqlite3.IntegrityError:
                    print("That student is already registered.")
            elif choice == "2":
                try:
                    student_id = int(input("Student ID: "))
                    course_id = int(input("Course ID: "))
                    enroll(conn, student_id, course_id)
                except ValueError:
                    print("IDs must be integers.")
            elif choice == "3":
                try:
                    student_id = int(input("Student ID: "))
                    print("Enrolled courses:", courses_for_student(conn, student_id))
                except ValueError:
                    print("Student ID must be an integer.")
            elif choice == "4":
                try:
                    course_id = int(input("Course ID: "))
                    print("Enrolled students:", students_for_course(conn, course_id))
                except ValueError:
                    print("Course ID must be an integer.")
            elif choice == "5":
                break
            else:
                print("Choose a listed option.")
    finally:
        conn.close()
        print("Enrollment database closed.")


if __name__ == "__main__":
    main()
