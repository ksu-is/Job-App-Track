from flask import Flask, render_template, request

app = Flask(__name__)

STATUSES = ["Interested", "Applied", "Interviewing", "Offer", "Closed"]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/add", methods=["POST"])
def add_application():
    company = request.form.get("company", "").strip()
    job_title = request.form.get("job_title", "").strip()
    deadline = request.form.get("deadline", "")
    status = request.form.get("status", "")

    if not company or not job_title:
        return render_template(
            "index.html",
            error="Please enter both a company and a job title."
        ), 400

    if status not in STATUSES:
        return render_template(
            "index.html",
            error="Please select a valid application status."
        ), 400

    application = {
        "company": company,
        "job_title": job_title,
        "deadline": deadline,
        "status": status
    }

    return render_template("confirmation.html", application=application)


if __name__ == "__main__":
    app.run(debug=True)