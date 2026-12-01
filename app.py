from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return """
    <h1>Job-App-Track</h1>
    <p>Keep track of your internship and job applications.</p>
    """


if __name__ == "__main__":
    app.run(debug=True)