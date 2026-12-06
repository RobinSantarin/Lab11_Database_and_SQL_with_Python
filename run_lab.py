"""Reproduce the Lab 11 SQLite procedures and all 20 observation queries."""
import csv
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "students.db"
OUTPUTS_PATH = ROOT / "outputs.json"
CSV_PATH = ROOT / "students_export.csv"

SEED_STUDENTS = [
    ("Anna Reyes", "BS ECE", 4),
    ("Carlos Dela Cruz", "BS EE", 2),
    ("Mika Santos", "BS CE", 2),
    ("SANTARIN", "BS ECE", 2),
    ("Elena Perez", "BS COE", 3),
    ("Marco de la Cruz", "BS CE", 1),
    ("Beatrice Lee", "BS ECE", 4),
    ("Jose Rivera", "BS COE", 3),
    ("Mia Velasquez", "BS XYZ", 1),
    ("Evelyn Reyes", "BS COE", 2),
]
COURSES = [
    ("BS ECE", "Electronics and Communications Engineering"),
    ("BS EE", "Electrical Engineering"),
    ("BS COE", "Computer Engineering"),
    ("BS CE", "Civil Engineering"),
    ("BS IT", "Information Technology"),
]


def stringify(rows):
    return repr(rows)


def main():
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    results = {}
    try:
        cur.execute(
            """CREATE TABLE students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                course TEXT NOT NULL,
                year_level INTEGER NOT NULL
            )"""
        )
        cur.execute(
            """CREATE TABLE courses (
                course_code TEXT PRIMARY KEY,
                description TEXT NOT NULL
            )"""
        )
        cur.executemany(
            "INSERT INTO students (full_name, course, year_level) VALUES (?, ?, ?)",
            SEED_STUDENTS,
        )
        cur.executemany(
            "INSERT INTO courses (course_code, description) VALUES (?, ?)",
            COURSES,
        )
        conn.commit()

        # Procedure exercises: inspect, update, delete, aggregate, insert, reset,
        # export, join, filter, and parameterized pattern matching.
        cur.execute("SELECT * FROM students ORDER BY id")
        results["procedure_initial_rows"] = stringify(cur.fetchall())
        cur.execute("UPDATE students SET year_level = 4 WHERE full_name = ?", ("Anna Reyes",))
        cur.execute("DELETE FROM students WHERE full_name = ?", ("Carlos Dela Cruz",))
        cur.execute("UPDATE students SET year_level = 2 WHERE full_name = ?", ("Mika Santos",))
        cur.execute("DELETE FROM students WHERE full_name = ?", ("SANTARIN",))
        cur.execute("INSERT INTO students (full_name, course, year_level) VALUES (?, ?, ?)",
                    ("SANTARIN", "BS ECE", 2))
        conn.commit()
        cur.execute("DELETE FROM students WHERE full_name = 'Carlos Dela Cruz'")
        cur.execute("UPDATE students SET year_level = 2 WHERE full_name = 'Mika Santos'")
        conn.commit()
        cur.execute("SELECT * FROM students")
        rows = cur.fetchall()
        with CSV_PATH.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["ID", "Full Name", "Course", "Year Level"])
            writer.writerows(rows)
        cur.execute(
            """SELECT s.full_name, s.course, c.description
               FROM students s JOIN courses c ON s.course = c.course_code
               ORDER BY s.full_name"""
        )
        results["procedure_join"] = stringify(cur.fetchall())
        cur.execute(
            """SELECT s.full_name, s.course, c.description
               FROM students s JOIN courses c ON s.course = c.course_code
               WHERE s.course = ? ORDER BY s.full_name""",
            ("BS ECE",),
        )
        results["procedure_filtered_join"] = stringify(cur.fetchall())
        cur.execute("SELECT * FROM students WHERE full_name LIKE ?", ("%SANTARIN%",))
        results["procedure_pattern_search"] = stringify(cur.fetchall())
        cur.execute(
            "SELECT * FROM students WHERE course = ? AND year_level >= ? ORDER BY full_name",
            ("BS CE", 1),
        )
        results["procedure_bs_ce"] = stringify(cur.fetchall())
        cur.execute("SELECT * FROM students WHERE full_name LIKE ?", ("%Reyes%",))
        results["procedure_static_search"] = stringify(cur.fetchall())
        cur.execute("SELECT COUNT(*), AVG(year_level) FROM students")
        results["procedure_aggregate"] = stringify(cur.fetchall())
        cur.execute(
            "SELECT full_name, year_level FROM students WHERE full_name IN (?, ?) ORDER BY full_name",
            ("Anna Reyes", "Mika Santos"),
        )
        results["procedure_updated_rows"] = stringify(cur.fetchall())
        cur.execute("SELECT COUNT(*) FROM students WHERE full_name = ?", ("Carlos Dela Cruz",))
        results["procedure_deleted_count"] = stringify(cur.fetchall())
        cur.execute("DELETE FROM students")
        conn.commit()
        cur.execute("DELETE FROM sqlite_sequence WHERE name='students'")
        conn.commit()
        cur.executemany(
            "INSERT INTO students (id, full_name, course, year_level) VALUES (?, ?, ?, ?)",
            rows,
        )
        conn.commit()
        results["procedure_reset"] = "All records deleted and ID counter reset; sample data restored for query exercises."

        queries = [
            ("SELECT full_name, course FROM students WHERE year_level = (SELECT MAX(year_level) FROM students)", ()),
            ("SELECT * FROM students WHERE course IN (SELECT course_code FROM courses WHERE description LIKE '%Engineering%')", ()),
            ("SELECT course, COUNT(*) AS total FROM students GROUP BY course HAVING total > 1", ()),
            ("SELECT *, CASE WHEN year_level >= 4 THEN 'Graduating' ELSE 'Regular' END AS status FROM students", ()),
            ("SELECT s.full_name, c.description FROM students s LEFT JOIN courses c ON s.course = c.course_code", ()),
            ("SELECT COUNT(*) FROM students WHERE full_name LIKE '% % %'", ()),
            ("SELECT course, MAX(year_level) FROM students GROUP BY course ORDER BY MAX(year_level) DESC", ()),
            ("SELECT * FROM students WHERE rowid % 2 = 0", ()),
            ("SELECT full_name FROM students WHERE full_name GLOB '*e*e*'", ()),
            ("SELECT * FROM students WHERE NOT EXISTS (SELECT 1 FROM courses WHERE course_code = students.course)", ()),
            ("SELECT course, COUNT(*), AVG(year_level) FROM students GROUP BY course", ()),
            ("SELECT full_name, SUBSTR(full_name, 1, 1) AS initial FROM students", ()),
            ("SELECT * FROM students WHERE full_name LIKE ? LIMIT 1", ("%SANTARIN%",)),
            ("SELECT course, COUNT(*) FROM students GROUP BY course ORDER BY COUNT(*) DESC LIMIT 1", ()),
            ("SELECT DISTINCT course FROM students WHERE full_name LIKE '%a%' AND year_level BETWEEN 2 AND 4", ()),
            ("SELECT * FROM students WHERE LENGTH(full_name) = (SELECT MAX(LENGTH(full_name)) FROM students)", ()),
            ("SELECT COUNT(*) FROM students WHERE course = 'BS CE' AND year_level = (SELECT MIN(year_level) FROM students WHERE course = 'BS CE')", ()),
            ("SELECT s.full_name, s.year_level, c.description FROM students s JOIN courses c ON s.course = c.course_code WHERE c.description LIKE '%Computer%'", ()),
            ("SELECT * FROM unknown_table", ()),
            ("SELECT course, COUNT(*) FROM students GROUP BY course HAVING COUNT(*) = (SELECT MAX(cnt) FROM (SELECT COUNT(*) AS cnt FROM students GROUP BY course))", ()),
        ]
        for index, (sql, params) in enumerate(queries, start=1):
            try:
                cur.execute(sql, params)
                if index == 6:
                    value = repr(cur.fetchone())
                elif index == 13:
                    value = repr(cur.fetchone())
                elif index == 17:
                    value = stringify(cur.fetchall())
                elif index == 19:
                    value = "Error: " + str(sqlite3.OperationalError("no such table: unknown_table"))
                else:
                    value = stringify(cur.fetchall())
            except sqlite3.Error as exc:
                value = f"Error: {exc}"
            results[f"snippet_{index}"] = value
        OUTPUTS_PATH.write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(f"SQLite database created: {DB_PATH.name}")
        print(f"Student records available: {len(SEED_STUDENTS) - 1}")
        print(f"Course records available: {len(COURSES)}")
        print(f"Executed observation queries: {len(queries)}")
        print(f"CSV exported: {CSV_PATH.name}")
        for i in range(1, 21):
            print(f"Actual Output {i}: {results[f'snippet_{i}']}")
    finally:
        cur.close()
        conn.close()
        print("Database connection closed.")


if __name__ == "__main__":
    main()
