"""
===========================================================================
api.py -- Smart Heart Monitoring Phone Case
===========================================================================
Phase 10: Flask REST API
  - POST /predict  accepts JSON sensor readings
  - Returns JSON with predicted health status

Usage:
    python api.py
    (starts server on http://127.0.0.1:5000)

Test with curl:
    curl -X POST http://127.0.0.1:5000/predict ^
         -H "Content-Type: application/json" ^
         -d "{\"HeartRate\":120,\"SpO2\":89,\"Temperature\":38.7,\"EDA_Moisture\":8,\"Pressure_Score\":75}"
===========================================================================
"""

import os
import sys
from flask import Flask, request, jsonify, render_template, redirect, url_for

# Add parent directory to sys.path so we can import predict.py and database.py
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.abspath(os.path.join(_THIS_DIR, ".."))
sys.path.insert(0, _THIS_DIR)

from predict import load_model, predict_single
from database import insert_reading, get_latest_reading, get_history
import database

app = Flask(__name__,
            template_folder=os.path.join(_PROJECT_ROOT, "templates"),
            static_folder=os.path.join(_PROJECT_ROOT, "static"))


@app.route("/", methods=["GET"])
def home():
    """Home page with API usage instructions."""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Smart Heart Monitor API</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 700px; margin: 40px auto; padding: 0 20px; }
            h1 { color: #2c3e50; }
            code { background: #ecf0f1; padding: 2px 6px; border-radius: 3px; }
            .endpoint { background: #f8f9fa; border-left: 4px solid #3498db; padding: 10px 15px; margin: 10px 0; }
            .note { background: #fff3cd; border-left: 4px solid #ffc107; padding: 10px 15px; margin: 10px 0; }
        </style>
    </head>
    <body>
        <h1>Smart Heart Monitor API</h1>
        <p>This API predicts heart health status (Normal / Warning / Critical) from sensor readings.</p>

        <h2>Available Endpoints</h2>

        <div class="endpoint">
            <strong>GET /health</strong> — Check if API is running<br>
            <a href="/health">Try it</a>
        </div>

        <div class="endpoint">
            <strong>POST /predict</strong> — Send sensor data and get a prediction<br>
            <small>Send JSON: {"HeartRate":120, "SpO2":89, "Temperature":38.7, "EDA_Moisture":8, "Pressure_Score":75}</small>
        </div>

        <div class="note">
            <strong>How to test with curl:</strong><br>
            <code>curl -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" -d '{"HeartRate":120,"SpO2":89,"Temperature":38.7,"EDA_Moisture":8,"Pressure_Score":75}'</code>
        </div>
    </body>
    </html>
    """

# -- Load model once at startup --
try:
    MODEL, SCALER = load_model()
    print("[OK] Model loaded successfully.")
except FileNotFoundError as e:
    print(f"[ERROR] {e}")
    print("[INFO] Run 'python train.py' first to train the model.")
    MODEL, SCALER = None, None


@app.route("/predict", methods=["POST"])
def predict():
    """
    POST /predict
    Expects JSON body with sensor readings:
    {
        "HeartRate": <float>,
        "SpO2": <float>,
        "Temperature": <float>,
        "EDA_Moisture": <float>,
        "Pressure_Score": <float>
    }
    Returns:
    {
        "status": "<Normal|Warning|Critical>",
        "status_code": <0|1|2>,
        "confidence": <float>
    }
    """
    if MODEL is None:
        return jsonify({"error": "Model not loaded. Run train.py first."}), 500

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Invalid JSON or missing Content-Type header."}), 400

    # Validate required fields
    required_fields = ["HeartRate", "SpO2", "Temperature",
                       "EDA_Moisture", "Pressure_Score"]
    missing = [f for f in required_fields if f not in data]
    if missing:
        return jsonify({
            "error": f"Missing required fields: {', '.join(missing)}"
        }), 400

    try:
        result = predict_single(data, MODEL, SCALER)
        return jsonify({
            "status": result["prediction"],
            "status_code": result["prediction_code"],
            "confidence": result["confidence"]
        }), 200
    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    model_loaded = MODEL is not None
    return jsonify({
        "status": "ok" if model_loaded else "model_not_loaded",
        "model_loaded": model_loaded
    }), 200


@app.route("/sensor_data", methods=["POST"])
def sensor_data():
    """
    POST /sensor_data
    Accepts sensor readings from ESP32 (with optional Activity_Level).
    Stores reading + prediction in database.
    
    Expects JSON:
    {
        "HeartRate": <float>,
        "SpO2": <float>,
        "Temperature": <float>,
        "EDA_Moisture": <float>,        (optional — defaults to 5.0)
        "Pressure_Score": <float>,
        "Activity_Level": <float>       (optional — defaults to 0.0)
    }
    Returns:
    {
        "id": <int>,
        "status": "<Normal|Warning|Critical>",
        "status_code": <0|1|2>,
        "confidence": <float>,
        "timestamp": "<ISO datetime>"
    }
    """
    if MODEL is None:
        return jsonify({"error": "Model not loaded. Run train.py first."}), 500

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Invalid JSON or missing Content-Type header."}), 400

    # Required fields
    required_fields = ["HeartRate", "SpO2", "Temperature", "Pressure_Score"]
    missing = [f for f in required_fields if f not in data]
    if missing:
        return jsonify({
            "error": f"Missing required fields: {', '.join(missing)}"
        }), 400

    # Fill defaults
    heart_rate = float(data["HeartRate"])
    spo2 = float(data["SpO2"])
    temperature = float(data["Temperature"])
    eda_moisture = float(data.get("EDA_Moisture", 5.0))
    pressure_score = float(data["Pressure_Score"])
    activity_level = float(data.get("Activity_Level", 0.0))

    # Build dict for prediction
    sensor_dict = {
        "HeartRate": heart_rate,
        "SpO2": spo2,
        "Temperature": temperature,
        "EDA_Moisture": eda_moisture,
        "Pressure_Score": pressure_score
    }

    try:
        result = predict_single(sensor_dict, MODEL, SCALER)
    except Exception as e:
        return jsonify({"error": f"Prediction failed: {str(e)}"}), 500

    # Insert into database
    row_id = insert_reading(
        heart_rate=heart_rate,
        spo2=spo2,
        temperature=temperature,
        eda_moisture=eda_moisture,
        pressure_score=pressure_score,
        activity_level=activity_level,
        predicted_status=result["prediction"],
        predicted_code=result["prediction_code"],
        confidence=result["confidence"]
    )

    # Fetch the inserted row to get the timestamp
    latest = get_latest_reading()

    return jsonify({
        "id": row_id,
        "status": result["prediction"],
        "status_code": result["prediction_code"],
        "confidence": result["confidence"],
        "timestamp": latest["timestamp"] if latest else None
    }), 201


@app.route("/latest", methods=["GET"])
def latest():
    """
    GET /latest
    Returns the most recent sensor reading + prediction.
    Returns 404 if no readings exist.
    """
    row = get_latest_reading()
    if row is None:
        return jsonify({"error": "No readings available yet."}), 404
    return jsonify(row), 200


@app.route("/history", methods=["GET"])
def history():
    """
    GET /history?n=20
    Returns the last N sensor readings ordered by time ascending.
    Default n=20, max n=100.
    """
    n = request.args.get("n", 20, type=int)
    if n < 1:
        n = 20
    if n > 100:
        n = 100
    rows = get_history(limit=n)
    return jsonify(rows), 200


# ---------------------------------------------------------------------------
# Dashboard & Data API endpoints
# ---------------------------------------------------------------------------

@app.route("/dashboard")
def dashboard():
    """Render the real-time monitoring dashboard."""
    return render_template("dashboard.html")


@app.route("/api/latest")
def api_latest():
    """GET /api/latest — latest reading + prediction (for dashboard)."""
    row = get_latest_reading()
    if row is None:
        return jsonify({"error": "No readings available yet."}), 404
    return jsonify(row), 200


@app.route("/api/history")
def api_history():
    """GET /api/history?n=20 — last N readings for chart (max 100)."""
    n = request.args.get("n", 20, type=int)
    if n < 1:
        n = 20
    if n > 100:
        n = 100
    rows = get_history(limit=n)
    return jsonify(rows), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    print(f"Starting Smart Heart Monitor on http://127.0.0.1:{port}/dashboard")
    app.run(host="127.0.0.1", port=port, debug=debug)
