"""Complete the supplied Lab 11 PDF while retaining all original pages."""
from pathlib import Path

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent
SOURCE_PDF = Path(r"C:\Users\Gab\Downloads\ComProg 1 Python Lab 11 Database.pdf")
OUTPUT_PDF = ROOT / "ComProg1_Lab11_Databases_SQL_SANTARIN_TUPM-26-1865_Completed.pdf"
IMAGE_DIR = ROOT / "actual_output_images"


def insert_text(page, rect, value, size=7.5, font="helv", lineheight=1.15):
    remaining = page.insert_textbox(
        pymupdf.Rect(*rect),
        value,
        fontsize=size,
        fontname=font,
        color=(0.05, 0.05, 0.05),
        lineheight=lineheight,
    )
    if remaining < -0.5:
        raise ValueError(f"Text does not fit its box: {value[:60]!r}")


def insert_image(page, rect, path):
    page.insert_image(pymupdf.Rect(*rect), filename=str(path), keep_proportion=True)


def add_code_pages(doc):
    listings = [
        ("Section III - SQLite procedures", ROOT / "run_lab.py"),
        ("Appendix E Exercise 1 - Course Enrollment Tracker", ROOT / "exercise1_enrollment.py"),
        ("Appendix E Exercise 2 - Attendance Recording System", ROOT / "exercise2_attendance.py"),
        ("Appendix E Exercise 3 - Profile Management", ROOT / "exercise3_profile.py"),
    ]
    page_number = 20
    for label, path in listings:
        lines = path.read_text(encoding="utf-8").splitlines()
        chunks = [lines[i:i + 86] for i in range(0, len(lines), 86)]
        for part, chunk in enumerate(chunks, 1):
            page = doc[19] if page_number == 20 else doc.new_page(width=612, height=792)
            title = label if len(chunks) == 1 else f"{label} (part {part}/{len(chunks)})"
            page.insert_text(
                pymupdf.Point(42, 42), title,
                fontsize=10, fontname="hebo", color=(0.05, 0.05, 0.05),
            )
            insert_text(
                page, (42, 55, 570, 744), "\n".join(chunk),
                size=5.65, font="cour", lineheight=1.08,
            )
            page_number += 1


def add_observation_rows(doc):
    observations = [
        "Anna Reyes and Beatrice Lee share the maximum year level (4).",
        "Only students in courses whose descriptions contain Engineering are returned.",
        "Three courses have more than one student; HAVING filters grouped counts.",
        "CASE labels year 4 as Graduating and all lower years as Regular.",
        "LEFT JOIN keeps all students; Mia's unmatched BS XYZ course is NULL.",
        "One record has a three-part name (two spaces).",
        "Maximum year levels are grouped by course and sorted high to low.",
        "The query returns the students whose SQLite rowid is even.",
        "GLOB is case-sensitive; matching names contain two lowercase e characters.",
        "Mia's BS XYZ record has no matching course catalog row.",
        "Each course is summarized by its student count and average year level.",
        "SUBSTR returns the first character of each full name.",
        "The parameterized keyword finds SANTARIN and LIMIT returns one row.",
        "COE and ECE tie; LIMIT 1 returns only one top course.",
        "Only distinct courses for matching names in years 2-4 are returned.",
        "Marco de la Cruz is the longest full name in this sample.",
        "One BS CE student is at the lowest BS CE year level.",
        "The join returns students whose course description contains Computer.",
        "SQLite raises a missing-table error, which the try/except catches.",
        "BS COE and BS ECE tie for the highest enrollment count.",
    ]
    page_rows = {
        10: (1, [125.22, 175.12, 232.75, 274.15, 328.55, 386.68, 440.68, 494.68, 544.20]),
        11: (9, [72.53, 117.02, 175.52, 220.55, 265.55, 315.45, 360.48, 409.18, 459.08, 512.30]),
        12: (18, [72.53, 135.03, 184.12, 247.15]),
    }
    for page_index, (first, borders) in page_rows.items():
        page = doc[page_index]
        for offset in range(len(borders) - 1):
            item = first + offset
            y0, y1 = borders[offset], borders[offset + 1]
            image = IMAGE_DIR / f"actual_{item:02}.png"
            if not image.exists():
                raise FileNotFoundError(image)
            insert_image(page, (510, y0 + 1.2, 646, y1 - 1.2), image)
            insert_text(
                page,
                (651, y0 + 3, 753, y1 - 2),
                observations[item - 1],
                size=5.4,
                lineheight=1.05,
            )


def add_page_title(page, title, subtitle=None):
    page.insert_text(pymupdf.Point(42, 42), title, fontsize=11, fontname="hebo")
    if subtitle:
        page.insert_text(pymupdf.Point(42, 59), subtitle, fontsize=7, fontname="helv")


def add_exercise_test_pages(doc):
    cases = [
        ("Appendix F — Exercise 1: Course Enrollment Tracker", "exercise1_test.png"),
        ("Appendix F — Exercise 2: Attendance Recording System", "exercise2_test.png"),
        ("Appendix F — Exercise 3: Profile Management with Image Upload", "exercise3_test.png"),
    ]
    for title, filename in cases:
        page = doc.new_page(width=612, height=792)
        add_page_title(page, title, "Actual run captured from the completed program.")
        image = IMAGE_DIR / filename
        with Image.open(image) as im:
            ratio = im.width / im.height
        width = 526
        height = width / ratio
        if height > 650:
            height = 650
            width = height * ratio
        x = (612 - width) / 2
        insert_image(page, (x, 82, x + width, 82 + height), image)


def add_procedure_test_page(doc):
    page = doc.new_page(width=612, height=792)
    add_page_title(
        page,
        "Section III — Procedure Execution Evidence",
        "SQLite database actions and query results produced by run_lab.py.",
    )
    image = IMAGE_DIR / "procedure_test.png"
    with Image.open(image) as im:
        ratio = im.width / im.height
    height, width = 670, min(526, 670 * ratio)
    height = width / ratio
    x = (612 - width) / 2
    insert_image(page, (x, 70, x + width, 70 + height), image)


def add_output_detail_pages(doc):
    for start in range(1, 21, 2):
        page = doc.new_page(width=612, height=792)
        add_page_title(
            page,
            f"Section IV — Actual Output Details ({start}-{start + 1})",
            "Browser screenshots of the actual SQLite query results; thumbnails are also in their matching table cells.",
        )
        for index, y in ((start, 78), (start + 1, 420)):
            page.insert_text(
                pymupdf.Point(45, y),
                f"Query {index} — Actual Output",
                fontsize=8,
                fontname="hebo",
            )
            image = IMAGE_DIR / f"actual_{index:02}.png"
            with Image.open(image) as im:
                ratio = im.width / im.height
            width = 518
            height = min(width / ratio, 300)
            width = min(width, height * ratio)
            x = (612 - width) / 2
            insert_image(page, (x, y + 9, x + width, y + 9 + height), image)


def add_procedure_notes(doc):
    page = doc.new_page(width=612, height=792)
    add_page_title(
        page,
        "Section III — Procedure and Try It Results",
        "Results are from the parameterized Python/SQLite execution in run_lab.py.",
    )
    text = (
        "Project setup: Python 3 and the sqlite3 standard library are used; requirements.txt "
        "lists Flask for Exercise 3. Run the scripts from this folder.\n\n"
        "Database connection and creation: students.db was created and the students and courses "
        "tables were confirmed. Ten initial student records and five course records were loaded.\n\n"
        "Insert/query/update/delete: sample records were queried; Anna Reyes was updated to year 4, "
        "Carlos Dela Cruz was deleted, Mika Santos was advanced to year 2, and SANTARIN was inserted "
        "with a parameterized statement.\n\n"
        "Filtering and sorting: the BS CE/year >= 1 and sorted BS ECE queries returned matching "
        "rows. Aggregate COUNT/AVG/GROUP BY queries returned the course statistics.\n\n"
        "Connection and reset: the table was cleared, sqlite_sequence reset, and the sample set "
        "restored for the 20 observation queries. The connection and cursor were closed.\n\n"
        "CSV export: students_export.csv was created with a header and query rows. JOIN, filtered "
        "JOIN, static Reyes search, and parameterized SANTARIN search were also executed.\n\n"
        "Additional evidence: the prior page contains the real procedure execution screenshot; "
        "the full query screenshots follow this page."
    )
    insert_text(page, (48, 84, 565, 690), text, size=9, lineheight=1.3)


def main():
    if not (IMAGE_DIR / "exercise1_test.png").exists():
        raise FileNotFoundError("Run capture_evidence.py before assembling the PDF.")
    doc = pymupdf.open(SOURCE_PDF)

    cover = doc[0]
    cover.insert_text(pymupdf.Point(112, 126), "SANTARIN", fontsize=9, fontname="helv")
    cover.insert_text(pymupdf.Point(145, 141), "TUPM-26-1865", fontsize=9, fontname="helv")

    add_observation_rows(doc)

    analysis = doc[13]
    answers = [
        (94, "Parameterized queries separate SQL from values, safely handle types, and prevent input from changing the query structure. They reduce SQL injection risk compared with string concatenation."),
        (194, "SQLite provides a schema, constraints, transactions, indexes, and reliable queries across related tables. Flat files do not enforce relationships or atomic updates and become harder to query consistently."),
        (294, "Use LEFT JOIN when every student must remain visible even without a matching course. Mia's BS XYZ record appears with a NULL course description because the catalog has no BS XYZ row."),
        (386, "Add UNIQUE constraints to identifying columns and use parameterized INSERT OR IGNORE or UPSERT. The database then prevents duplicates even when application code is run repeatedly."),
        (484, "SQLite permits only one writer at a time, so heavy concurrent writes can cause locking and slowdowns. Keep transactions short, consider WAL, or move multi-user workloads to PostgreSQL."),
    ]
    for y, answer in answers:
        insert_text(analysis, (48, y, 565, y + 38), answer, size=7.6, lineheight=1.1)
    insert_text(
        analysis,
        (48, 568, 565, 620),
        "Using Python's sqlite3 module, I created tables and inserted sample records with parameterized SQL. I queried, filtered, sorted, updated, deleted, grouped, and joined the data, and used LIKE/GLOB searches and CSV export. The exercises showed how constraints, transactions, and proper connection closing help maintain reliable data in a Python application.",
        size=7.4,
        lineheight=1.12,
    )
    insert_text(
        analysis,
        (48, 658, 565, 726),
        "I connected Python to SQLite, created and manipulated relational tables, and completed insertion, retrieval, update, and deletion tasks. I practiced parameterized queries, aggregates, joins, and search filters, and learned to commit or roll back transactions and close database resources responsibly.",
        size=7.4,
        lineheight=1.12,
    )

    appendix = doc[18]
    insert_text(
        appendix,
        (72, 100, 560, 116),
        "Complete, executable solutions are provided on continuation pages 20-28.",
        size=6.5,
    )
    insert_text(
        appendix,
        (72, 148, 560, 164),
        "The three genuine exercise test screenshots are on continuation pages 29-31.",
        size=6.5,
    )

    add_code_pages(doc)
    add_exercise_test_pages(doc)
    add_procedure_test_page(doc)
    add_output_detail_pages(doc)
    add_procedure_notes(doc)
    doc.save(OUTPUT_PDF, garbage=4, deflate=True)
    print(OUTPUT_PDF)
    print("pages:", len(doc))


if __name__ == "__main__":
    main()
