
from flask import Flask, render_template, jsonify
import json
from pathlib import Path

app = Flask(__name__)

# Forecast JSON file location
FORECAST_FILE = Path("smog_outputs/smog_forecast_results.json")


@app.route("/")
def dashboard():
    return render_template("index.html")


# API: Get 24-hour AQI forecasts and city warnings
@app.route("/api/forecast")
def get_forecast():

    if not FORECAST_FILE.exists():
        return jsonify({
            "error": "Forecast data not found."
        }), 404

    try:
        with open(FORECAST_FILE, "r", encoding="utf-8") as file:
            forecast_data = json.load(file)

        return jsonify(forecast_data)

    except (json.JSONDecodeError, OSError) as error:
        return jsonify({
            "error": str(error)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
