"""
===========================================================================
predict.py -- Smart Heart Monitoring Phone Case
===========================================================================
Phase 9: Prediction Script
  - Loads trained model (models/heart_monitor.pkl)
  - Takes sensor readings as dictionary input
  - Returns numeric prediction mapped to human-readable status

Usage:
    python predict.py   (runs with hardcoded demo values)
    or import predict; predict.predict_single({...})
===========================================================================
"""

import os
import json
import joblib
import numpy as np
import pandas as pd

# -- Paths (absolute, based on script location) --
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH  = os.path.join(_SCRIPT_DIR, "models", "heart_monitor.pkl")
SCALER_PATH = os.path.join(_SCRIPT_DIR, "models", "scaler.pkl")

# Class label mapping
CLASS_MAP = {0: "Normal", 1: "Warning", 2: "Critical"}

# Feature order expected by the model
FEATURE_ORDER = ["HeartRate", "SpO2", "Temperature",
                 "EDA_Moisture", "Pressure_Score"]


def load_model():
    """Load the trained Random Forest model (and scaler if available)."""
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model not found at {MODEL_PATH}. "
            "Run train.py first to train and save the model."
        )
    model = joblib.load(MODEL_PATH)
    scaler = None
    if os.path.exists(SCALER_PATH):
        scaler = joblib.load(SCALER_PATH)
    return model, scaler


def predict_single(sensor_dict, model=None, scaler=None):
    """
    Predict health status from a single set of sensor readings.

    Parameters
    ----------
    sensor_dict : dict
        Must contain keys: HeartRate, SpO2, Temperature, EDA_Moisture,
        Pressure_Score.
    model : object, optional
        Pre-loaded model. If None, loads from disk.
    scaler : object, optional
        Pre-loaded scaler. If None, loads from disk.

    Returns
    -------
    dict
        {"prediction": "<status_string>",
         "prediction_code": <int>,
         "confidence": <float>}
    """
    if model is None:
        model, scaler = load_model()

    # Build feature vector in the correct order using a DataFrame to preserve feature names
    features = pd.DataFrame([[sensor_dict[col] for col in FEATURE_ORDER]], columns=FEATURE_ORDER)

    # The model was trained on raw features (RF is tree-based, no scaling needed)
    # but if a scaler is available and model expects scaled input we apply it
    # (For RF we trained on raw data, so no scaling needed.)

    pred_code = model.predict(features)[0]
    proba = model.predict_proba(features)[0]
    confidence = float(np.max(proba))

    return {
        "prediction": CLASS_MAP.get(int(pred_code), "Unknown"),
        "prediction_code": int(pred_code),
        "confidence": round(confidence, 4)
    }


# =========================================================================
# DEMO / CLI usage
# =========================================================================
if __name__ == "__main__":
    print("=" * 60)
    print("Smart Heart Monitor -- Prediction Demo")
    print("=" * 60)

    # Hardcoded demo input (as specified in requirements)
    demo_input = {
        "HeartRate": 120,
        "SpO2": 89,
        "Temperature": 38.7,
        "EDA_Moisture": 8,
        "Pressure_Score": 75
    }

    print("\nInput sensor readings:")
    for k, v in demo_input.items():
        print(f"  {k:20s} = {v}")

    try:
        model, scaler = load_model()
        result = predict_single(demo_input, model, scaler)

        print(f"\nPrediction:")
        print(f"  Status (code) : {result['prediction_code']}")
        print(f"  Status (label): {result['prediction']}")
        print(f"  Confidence     : {result['confidence']:.2%}")

        # Also output as JSON for programmatic use
        print(f"\nJSON output:")
        print(json.dumps(result, indent=2))

    except FileNotFoundError as e:
        print(f"\n[ERROR] {e}")
    except Exception as e:
        print(f"\n[ERROR] Prediction failed: {e}")