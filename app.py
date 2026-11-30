"""Main entry point for the HealthTrack Flask application."""

from flask import Flask, render_template

from database.db import init_db
from routes.symptom_routes import symptom_bp


app = Flask(__name__)
app.register_blueprint(symptom_bp)

# Create the database tables when the application starts.
init_db()


@app.route("/")
def home():
    """Render the HealthTrack home page."""
    return render_template("index.html")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)