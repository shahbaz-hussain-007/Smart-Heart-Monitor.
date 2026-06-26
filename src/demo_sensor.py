"""
===========================================================================
src/demo_sensor.py -- Smart Heart Monitoring Phone Case
===========================================================================
Phase 11: Demo Sensor Simulation
  - generate_demo_readings() randomly generates realistic sensor values
    within physiologically plausible ranges
  - Feeds them into the trained model
  - Displays sensor readings and predicted health status

Ranges used:
    HeartRate:      60 - 150 bpm
    SpO2:           84 - 99 %
    Temperature:    36 - 39.5 C
    EDA_Moisture:   0.5 - 12 (arbitrary units)
    Pressure_Score: 1 - 95 (arbitrary score)

Usage:
    python -m src.demo_sensor
===========================================================================
"""

import os
import sys
import json
import random
import warnings

import numpy as np
import joblib

# Suppress the "X does not have valid feature names" warning since we
# are using NumPy arrays without column names for demo purposes
warnings.filterwarnings("ignore", message="X does not have valid feature names")

# Add parent directory to path so we can import predict.py
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from predict import load_model, predict_single

# -- Sensor value ranges --
SENSOR_RANGES = {
    "HeartRate":      (60.0, 150.0),
    "SpO2":           (84.0, 99.0),
    "Temperature":    (36.0, 39.5),
    "EDA_Moisture":   (0.5, 12.0),
    "Pressure_Score": (1.0, 95.0),
}

# Class color / icon mapping for display
CLASS_STYLE = {
    0: ("[SAFE]  ", "Normal"),
    1: ("[CAUTION]", "Warning"),
    2: ("[DANGER]", "Critical"),
}


def generate_demo_readings():
    """
    Generate a single set of random but realistic sensor readings.

    Returns
    -------
    dict
        Keys: HeartRate, SpO2, Temperature, EDA_Moisture, Pressure_Score
    """
    readings = {}
    for sensor, (lo, hi) in SENSOR_RANGES.items():
        # Use a normal-ish distribution biased toward the middle of the range
        # to produce more realistic mixtures of normal/warning/critical cases
        mean = (lo + hi) / 2.0
        std = (hi - lo) / 6.0  # ~99.7% within range
        value = np.random.normal(mean, std)
        value = np.clip(value, lo, hi)
        readings[sensor] = round(value, 1)
    return readings


def run_demo_batch(num_samples=5):
    """
    Generate and predict on multiple random sensor samples.

    Parameters
    ----------
    num_samples : int
        Number of sensor readings to simulate.
    """
    # Load model once
    try:
        model, scaler = load_model()
    except FileNotFoundError as e:
        print(f"[ERROR] {e}")
        print("Run 'python train.py' first to train the model.")
        return

    print("=" * 65)
    print("  SMART HEART MONITOR -- DEMO SENSOR SIMULATION")
    print("=" * 65)

    for i in range(num_samples):
        readings = generate_demo_readings()
        result = predict_single(readings, model, scaler)
        code = result["prediction_code"]
        label = result["prediction"]
        conf = result["confidence"]

        tag, _ = CLASS_STYLE.get(code, ("[?]", "Unknown"))

        print(f"\n--- Sample {i+1} ---")
        print(f"  {tag} Predicted: {label:10s}  (conf: {conf:.1%})")
        print(f"  Sensor readings:")
        for k, v in readings.items():
            print(f"    {k:20s} = {v}")


def interactive_mode():
    """Let the user generate readings on demand by pressing Enter."""
    try:
        model, scaler = load_model()
    except FileNotFoundError as e:
        print(f"[ERROR] {e}")
        return

    print("=" * 65)
    print("  SMART HEART MONITOR -- INTERACTIVE DEMO")
    print("=" * 65)
    print("  Press Enter for a new random reading.")
    print("  Type 'q' and press Enter to quit.\n")

    while True:
        try:
            cmd = input("Next reading? [Enter/q]: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if cmd == "q":
            break

        readings = generate_demo_readings()
        result = predict_single(readings, model, scaler)
        code = result["prediction_code"]
        label = result["prediction"]
        conf = result["confidence"]

        tag, _ = CLASS_STYLE.get(code, ("[?]", "Unknown"))
        print(f"\n  {tag} {label:10s}  (conf: {conf:.1%})")
        for k, v in readings.items():
            print(f"    {k:20s} = {v}")
        print()


# =========================================================================
# CLI entry point
# =========================================================================
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Smart Heart Monitor -- Demo Sensor Simulation"
    )
    parser.add_argument(
        "--samples", type=int, default=5,
        help="Number of samples to generate (default: 5)"
    )
    parser.add_argument(
        "--interactive", action="store_true",
        help="Run in interactive mode (press Enter for new readings)"
    )
    args = parser.parse_args()

    if args.interactive:
        interactive_mode()
    else:
        run_demo_batch(num_samples=args.samples)