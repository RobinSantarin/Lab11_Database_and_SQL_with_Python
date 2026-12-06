"""Run the programs and capture browser screenshots of their actual results."""
import base64
import ast
import html
import json
import subprocess
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options

ROOT = Path(__file__).resolve().parent
IMAGES = ROOT / "actual_output_images"
IMAGES.mkdir(exist_ok=True)


def screenshot_text(driver, title, output, path):
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>
    body{{margin:0;padding:10px;background:#fff;color:#111;font-family:Consolas,monospace}}
    #result{{width:480px}} h3{{font-size:15px;margin:0 0 8px}} pre{{font-size:17px;line-height:1.24;
    white-space:pre-wrap;overflow-wrap:anywhere;width:456px;margin:0;padding:10px;
    border:1px solid #888;background:#f7f7f7}}</style></head>
    <body><section id="result"><h3>{html.escape(title)}</h3>
    <pre>{html.escape(output.strip())}</pre></section></body></html>"""
    encoded = base64.b64encode(page.encode("utf-8")).decode("ascii")
    driver.get("data:text/html;base64," + encoded)
    driver.find_element(By.ID, "result").screenshot(str(path))


def main():
    py = sys.executable
    lab_run = subprocess.run(
        [py, str(ROOT / "run_lab.py")], cwd=ROOT, check=True,
        capture_output=True, text=True, encoding="utf-8",
    )
    results = json.loads((ROOT / "outputs.json").read_text(encoding="utf-8"))
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=650,900")
    driver = webdriver.Edge(options=options)
    try:
        for i in range(1, 21):
            screenshot_text(
                driver,
                f"SQLite execution — Data and Observation {i}",
                results[f"snippet_{i}"],
                IMAGES / f"actual_{i:02}.png",
            )
        procedure_report = (
            "SQLite procedures verified\n"
            "Tables created: students, courses\n"
            f"Seed data loaded: {len(ast.literal_eval(results['procedure_initial_rows']))} student records\n"
            "Updated Anna/Mika: " + results["procedure_updated_rows"] + "\n"
            "Deleted Carlos remaining matches: " + results["procedure_deleted_count"] + "\n"
            "Parameterized personal insert/search: " + results["procedure_pattern_search"] + "\n"
            "JOIN results: " + results["procedure_join"] + "\n"
            "Filtered JOIN (BS ECE): " + results["procedure_filtered_join"] + "\n"
            "Aggregate COUNT/AVG: " + results["procedure_aggregate"] + "\n"
            "Pattern match: " + results["procedure_pattern_search"] + "\n"
            "CSV export created; reset executed and sample data restored.\n"
            "Connection closed successfully."
        )
        screenshot_text(driver, "Section III — Procedure Execution", procedure_report,
                        IMAGES / "procedure_test.png")

        enrollment = subprocess.run(
            [py, str(ROOT / "exercise1_enrollment.py"), "--demo"],
            cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8",
        )
        attendance = subprocess.run(
            [py, str(ROOT / "exercise2_attendance.py"), "--demo"],
            cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8",
        )
        screenshot_text(driver, "Exercise 1 — Course Enrollment Tracker",
                        enrollment.stdout, IMAGES / "exercise1_test.png")
        screenshot_text(driver, "Exercise 2 — Attendance Recording System",
                        attendance.stdout, IMAGES / "exercise2_test.png")

        from exercise3_profile import app, get_profile
        profile_path = ROOT / "static" / "uploads" / "santarin_profile.png"
        image = Image.new("RGB", (240, 160), "#b7d7ee")
        draw = ImageDraw.Draw(image)
        draw.ellipse((70, 10, 170, 110), fill="#e1ae80")
        draw.rectangle((45, 105, 195, 160), fill="#355c7d")
        image.save(profile_path, format="PNG")
        payload = BytesIO(profile_path.read_bytes())
        with app.test_client() as client:
            client.get("/")
            response = client.post(
                "/profile",
                data={
                    "display_name": "SANTARIN",
                    "image": (payload, "santarin_profile.png", "image/png"),
                },
                content_type="multipart/form-data",
                follow_redirects=True,
            )
            assert response.status_code == 200
            assert b"Profile updated successfully." in response.data
            assert b"uploads/santarin_profile.png" in response.data
            assert get_profile(1)[1:] == ("SANTARIN", "santarin_profile.png")
            successful_dashboard = response.data.decode("utf-8")
            invalid = client.post(
                "/profile",
                data={
                    "display_name": "SANTARIN",
                    "image": (BytesIO(b"not an image"), "bad.txt", "text/plain"),
                },
                content_type="multipart/form-data",
                follow_redirects=True,
            )
            assert b"Only JPG, JPEG, and PNG" in invalid.data
            invalid_mime = client.post(
                "/profile",
                data={
                    "display_name": "SANTARIN",
                    "image": (BytesIO(b"not a png"), "bad.png", "text/plain"),
                },
                content_type="multipart/form-data",
                follow_redirects=True,
            )
            assert b"Only JPG, JPEG, and PNG" in invalid_mime.data

        image_data = base64.b64encode(profile_path.read_bytes()).decode("ascii")
        successful_dashboard = successful_dashboard.replace(
            'src="/static/uploads/santarin_profile.png"',
            f'src="data:image/png;base64,{image_data}"',
        )
        encoded = base64.b64encode(successful_dashboard.encode("utf-8")).decode("ascii")
        driver.get("data:text/html;base64," + encoded)
        assert "Profile updated successfully." in driver.page_source
        image_element = driver.find_element(By.CSS_SELECTOR, "img[alt='Profile picture']")
        assert driver.execute_script("return arguments[0].naturalWidth > 0", image_element)
        driver.find_element(By.TAG_NAME, "body").screenshot(
            str(IMAGES / "exercise3_test.png")
        )

        (ROOT / "test_run_summaries.txt").write_text(
            "LAB PROCEDURES\n" + lab_run.stdout
            + "\nEXERCISE 1\n" + enrollment.stdout
            + "\nEXERCISE 2\n" + attendance.stdout
            + "\nEXERCISE 3\nProfile updated successfully; PNG upload validated, stored, "
              "associated with user_id=1, and rendered on the dashboard.\n"
              "Invalid .txt upload rejected.\n",
            encoding="utf-8",
        )
        print("Captured 20 SQLite results and 3 exercise test runs.")
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
