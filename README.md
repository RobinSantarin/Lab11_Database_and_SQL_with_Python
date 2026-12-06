# Activity 11 — Databases & SQL with Python

Student: SANTARIN — TUPM-26-1865

## Environment

From this folder in PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt notebook ipykernel
python -m ipykernel install --user --name=lab11_sqlite --display-name "Python (Lab 11 SQLite)"
```

## Laboratory procedures

```powershell
python run_lab.py
```

This recreates `students.db`, performs the Lab 11 database procedures and all
20 Data and Observation queries, and writes `students_export.csv` and
`outputs.json`.

## Additional exercises

```powershell
python exercise1_enrollment.py
python exercise2_attendance.py
python exercise3_profile.py
```

Use `--demo` with Exercises 1 and 2 to run the reproducible example sessions.
Exercise 3 starts the Flask profile page at `http://127.0.0.1:5000/`.

`capture_evidence.py` runs the examples, validates the profile upload and
captures the output images used in the completed PDF.
