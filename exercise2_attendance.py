"""CLI attendance tracker with date-aware student and date filters."""
import sqlite3
import sys
from datetime import date
from pathlib import Path

DB = Path(__file__).with_name("attendance.db")


def connect():
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(
        """CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL REFERENCES students(id),
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
            UNIQUE(student_id, attendance_date)
        );"""
    )
    with conn:
        conn.execute("INSERT OR IGNORE INTO students(full_name) VALUES (?)", ("SANTARIN",))
        conn.execute("INSERT OR IGNORE INTO students(full_name) VALUES (?)", ("Ana Reyes",))
    return conn


def save_attendance(conn, student, date_text, status):
    parsed_date = date.fromisoformat(date_text)
    normalized_status = status.title()
    if normalized_status not in {"Present", "Absent"}:
        raise ValueError("Status must be Present or Absent.")
    with conn:
        conn.execute("INSERT OR IGNORE INTO students(full_name) VALUES (?)", (student,))
        row = conn.execute("SELECT id FROM students WHERE full_name=?", (student,)).fetchone()
        cur = conn.execute(
            """INSERT OR REPLACE INTO attendance(student_id, attendance_date, status)
               VALUES (?, DATE(?), ?)""",
            (row[0], parsed_date.isoformat(), normalized_status),
        )
    return cur.rowcount


def records(conn, student=None, date_text=None):
    sql = """SELECT s.full_name, DATE(a.attendance_date), a.status
             FROM attendance a JOIN students s ON s.id=a.student_id"""
    conditions, params = [], []
    if student:
        conditions.append("s.full_name = ?")
        params.append(student)
    if date_text:
        conditions.append("DATE(a.attendance_date) = DATE(?)")
        params.append(date.fromisoformat(date_text).isoformat())
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY DATE(a.attendance_date), s.full_name"
    return conn.execute(sql, params).fetchall()


def demo(conn):
    print("Attendance Recording System")
    print("Saved:", save_attendance(conn, "SANTARIN", "2026-11-28", "Present"))
    print("Saved:", save_attendance(conn, "Ana Reyes", "2026-11-28", "Absent"))
    print("All attendance:", records(conn))
    print("Filter by student (DATE()):", records(conn, student="SANTARIN"))
    print("Filter by date (DATE()):", records(conn, date_text="2026-11-28"))
    print("Dashboard summary:", conn.execute(
        """SELECT DATE(attendance_date), status, COUNT(*)
           FROM attendance GROUP BY DATE(attendance_date), status
           ORDER BY DATE(attendance_date), status"""
    ).fetchall())


def main():
    conn = connect()
    try:
        if "--demo" in sys.argv:
            demo(conn)
            return
        while True:
            print("\n1 Record attendance  2 Filter by student  3 Filter by date")
            print("4 Dashboard  5 Quit")
            choice = input("Choice: ").strip()
            if choice == "1":
                try:
                    name = input("Student name: ").strip()
                    date_text = input("Date (YYYY-MM-DD): ").strip()
                    status = input("Status (Present/Absent): ").strip()
                    save_attendance(conn, name, date_text, status)
                    print("Attendance record saved successfully.")
                except (ValueError, sqlite3.Error) as exc:
                    print("Could not save attendance:", exc)
            elif choice == "2":
                print("Records:", records(conn, student=input("Student name: ").strip()))
            elif choice == "3":
                try:
                    print("Records:", records(conn, date_text=input("Date (YYYY-MM-DD): ").strip()))
                except ValueError as exc:
                    print("Invalid date:", exc)
            elif choice == "4":
                print("Attendance dashboard:", conn.execute(
                    """SELECT DATE(attendance_date), status, COUNT(*)
                       FROM attendance GROUP BY DATE(attendance_date), status"""
                ).fetchall())
            elif choice == "5":
                break
            else:
                print("Choose a listed option.")
    finally:
        conn.close()
        print("Attendance database closed.")


if __name__ == "__main__":
    main()
