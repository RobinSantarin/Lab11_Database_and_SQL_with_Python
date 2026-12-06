"""Flask profile management exercise: validated image upload and user association."""
import os
import sqlite3
from pathlib import Path

from flask import Flask, flash, redirect, render_template_string, request, session, url_for
from werkzeug.utils import secure_filename

ROOT = Path(__file__).resolve().parent
DB = ROOT / "profiles.db"
UPLOAD_FOLDER = ROOT / "static" / "uploads"
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
ALLOWED_MIMES = {"image/jpeg", "image/png"}

app = Flask(__name__)
app.secret_key = "activity-11-profile-demo"
app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)

TEMPLATE = """<!doctype html>
<html><head><meta charset="utf-8"><title>Profile Dashboard</title>
<style>body{font:16px Arial;margin:35px;color:#243447}form{margin:18px 0}
img{max-width:180px;max-height:180px;border:1px solid #aaa}label{display:block;margin:10px 0}</style></head>
<body><h1>Profile Dashboard</h1>
{% with messages=get_flashed_messages() %}{% for message in messages %}
<p class="flash">{{ message }}</p>{% endfor %}{% endwith %}
{% if user %}<h2>{{ user[1] }}</h2>
{% if user[2] %}<img src="{{ url_for('static', filename='uploads/' + user[2]) }}" alt="Profile picture">{% endif %}
{% endif %}
<form method="post" action="{{ url_for('update_profile') }}" enctype="multipart/form-data">
<label>Display name <input name="display_name" required value="{{ user[1] if user else '' }}"></label>
<label>Profile picture <input name="image" type="file" accept=".jpg,.jpeg,.png" required></label>
<button type="submit">Update profile</button></form></body></html>"""


def initialize():
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS user_profiles (
                user_id INTEGER PRIMARY KEY,
                display_name TEXT NOT NULL,
                image_filename TEXT
            )"""
        )
        conn.execute(
            "INSERT OR IGNORE INTO user_profiles(user_id, display_name) VALUES (?, ?)",
            (1, "SANTARIN"),
        )


def get_profile(user_id):
    with sqlite3.connect(DB) as conn:
        return conn.execute(
            "SELECT user_id, display_name, image_filename FROM user_profiles WHERE user_id=?",
            (user_id,),
        ).fetchone()


def allowed_image(upload):
    extension = upload.filename.rsplit(".", 1)[-1].lower() if "." in upload.filename else ""
    return extension in ALLOWED_EXTENSIONS and upload.mimetype in ALLOWED_MIMES


@app.before_request
def set_demo_user():
    session.setdefault("user_id", 1)


@app.get("/")
def dashboard():
    return render_template_string(TEMPLATE, user=get_profile(session["user_id"]))


@app.post("/profile")
def update_profile():
    display_name = request.form.get("display_name", "").strip()
    upload = request.files.get("image")
    if not display_name or upload is None or not upload.filename:
        flash("Display name and profile image are required.")
        return redirect(url_for("dashboard"))
    if not allowed_image(upload):
        flash("Only JPG, JPEG, and PNG image files are allowed.")
        return redirect(url_for("dashboard"))
    filename = secure_filename(upload.filename)
    if not filename:
        flash("The uploaded filename is invalid.")
        return redirect(url_for("dashboard"))
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    upload.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
    with sqlite3.connect(DB) as conn:
        conn.execute(
            """UPDATE user_profiles SET display_name=?, image_filename=?
               WHERE user_id=?""",
            (display_name, filename, session["user_id"]),
        )
    flash("Profile updated successfully.")
    return redirect(url_for("dashboard"))


initialize()

if __name__ == "__main__":
    app.run(debug=False)
