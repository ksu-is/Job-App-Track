import os
import tempfile
from threading import Lock
import csv
from pathlib import Path
from uuid import uuid4

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

STATUSES = ["Interested", "Applied", "Interviewing", "Offer", "Closed"]
CSV_FILE = Path(__file__).parent / "applications.csv"
FIELD_NAMES = ["id", "company", "job_title", "deadline", "status"]
DATA_LOCK = Lock()

def load_applications():
    if not CSV_FILE.exists():
        return []

    with CSV_FILE.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)
    def save_applications(applications):
     temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            newline="",
            encoding="utf-8",
            dir=CSV_FILE.parent,
            delete=False
        ) as file:
            temporary_path = Path(file.name)
            writer = csv.DictWriter(file, fieldnames=FIELD_NAMES)
            writer.writeheader()
            writer.writerows(applications)

        os.replace(temporary_path, CSV_FILE)

    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()

def save_applications(applications):
    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            newline="",
            encoding="utf-8",
            dir=CSV_FILE.parent,
            delete=False
        ) as file:
            temporary_path = Path(file.name)
            writer = csv.DictWriter(file, fieldnames=FIELD_NAMES)
            writer.writeheader()
            writer.writerows(applications)

        os.replace(temporary_path, CSV_FILE)

    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()
@app.route("/")
def home():
    search = request.args.get("search", "").strip()
    selected_status = request.args.get("status", "")

    if selected_status and selected_status not in STATUSES:
        return "Please select a valid application status.", 400

    try:
        applications = load_applications()
    except (OSError, csv.Error, UnicodeError):
        return render_template(
            "index.html",
            error="Saved applications could not be loaded.",
            applications=[],
            search=search,
            selected_status=selected_status,
            statuses=STATUSES
        ), 500

    if search:
        search_text = search.casefold()
        applications = [
            application
            for application in applications
            if search_text in application["company"].casefold()
            or search_text in application["job_title"].casefold()
        ]

    if selected_status:
        applications = [
            application
            for application in applications
            if application["status"] == selected_status
        ]

    return render_template(
        "index.html",
        applications=applications,
        search=search,
        selected_status=selected_status,
        statuses=STATUSES
    )


@app.route("/add", methods=["POST"])
def add_application():
    company = request.form.get("company", "").strip()
    job_title = request.form.get("job_title", "").strip()
    deadline = request.form.get("deadline", "")
    status = request.form.get("status", "")

    if not company or not job_title:
        return render_template(
            "index.html",
            error="Please enter both a company and a job title.",
            search=search
        ), 400

    if status not in STATUSES:
        return render_template(
            "index.html",
            error="Please select a valid application status.",
            search=search
        ), 400

    application = {
        "id": uuid4().hex,
        "company": company,
        "job_title": job_title,
        "deadline": deadline,
        "status": status
    }

    try:
        with DATA_LOCK, CSV_FILE.open("a+", newline="", encoding="utf-8") as file:
            file.seek(0, 2)
            writer = csv.DictWriter(file, fieldnames=FIELD_NAMES)

            if file.tell() == 0:
                writer.writeheader()

            writer.writerow(application)
    except OSError:
        return render_template(
            "index.html",
            error="The application could not be saved. Please try again.",
            search=search
        ), 500

    return redirect(url_for("saved"))


@app.route("/saved")
def saved():
    return render_template("confirmation.html")

@app.route("/update/<application_id>", methods=["POST"])
def update_status(application_id):
    status = request.form.get("status", "")

    if status not in STATUSES:
        return "Please select a valid application status.", 400

    try:
        with DATA_LOCK:
            applications = load_applications()

            application = next(
                (
                    item for item in applications
                    if item["id"] == application_id
                ),
                None
            )

            if application is None:
                return "Application could not be found.", 404

            application["status"] = status
            save_applications(applications)

    except (OSError, csv.Error, UnicodeError):
        return "The status could not be saved. Please try again.", 500

    return redirect(url_for("home"))
@app.route("/delete/<application_id>", methods=["POST"])
def delete_application(application_id):
    if request.form.get("confirm_delete") != "yes":
        return "Please confirm that you want to delete this application.", 400

    try:
        with DATA_LOCK:
            applications = load_applications()

            remaining_applications = [
                application
                for application in applications
                if application["id"] != application_id
            ]

            if len(remaining_applications) == len(applications):
                return "Application could not be found.", 404

            save_applications(remaining_applications)

    except (OSError, csv.Error, UnicodeError):
        return "The application could not be deleted. Please try again.", 500

    return redirect(url_for("home"))
if __name__ == "__main__":
    app.run(debug=True)
