# frontend\app.py

from flask import Flask, render_template, request
import requests
import os

app = Flask(__name__)

# URL of your FastAPI backend
FASTAPI_BACKEND = os.getenv("FASTAPI_BACKEND", "http://127.0.0.1:8000")

@app.route("/", methods=["GET", "POST"])
def index():
    """
    Home page for URL shortener.
    Handles form submission and sends POST request to FastAPI backend.
    """
    short_url = None
    error_message = None

    if request.method == "POST":
        original_url = request.form.get("original_url")
        if original_url:
            try:
                response = requests.post(
                    f"{FASTAPI_BACKEND}/shorten",
                    json={"original_url": original_url},
                    timeout=5
                )
                if response.status_code == 200:
                    data = response.json()
                    short_url = data.get("short_url")
                else:
                    error_message = f"Error: {response.text}"
            except requests.exceptions.RequestException as e:
                error_message = f"Error: {e}"

    return render_template("index.html", short_url=short_url, error_message=error_message)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
