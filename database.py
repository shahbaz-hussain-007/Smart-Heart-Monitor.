"""
===========================================================================
database.py -- Smart Heart Monitoring: Database Persistence
===========================================================================
Creates and manages the sensor_readings table for storing ESP32 sensor data
along with model predictions.
===========================================================================
"""

import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "database.db")


def get_connection():
    """Get a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the sensor_readings table if it doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            HeartRate REAL,
            SpO2 REAL,
            Temperature REAL,
            EDA_Moisture REAL,
            Pressure_Score REAL,
            Activity_Level REAL,
            predicted_status TEXT,
            predicted_code INTEGER,
            confidence REAL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def insert_reading(heart_rate, spo2, temperature, eda_moisture, pressure_score,
                   activity_level, predicted_status, predicted_code, confidence):
    """
    Insert a sensor reading + prediction into the database.
    Returns the row ID of the inserted record.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO sensor_readings
            (HeartRate, SpO2, Temperature, EDA_Moisture, Pressure_Score,
             Activity_Level, predicted_status, predicted_code, confidence)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (heart_rate, spo2, temperature, eda_moisture, pressure_score,
          activity_level, predicted_status, predicted_code, confidence))
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def get_latest_reading():
    """
    Fetch the most recent sensor reading + prediction.
    Returns None if no records exist.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM sensor_readings
        ORDER BY id DESC
        LIMIT 1
    """)
    row = cursor.fetchone()
    conn.close()
    if row is None:
        return None
    return dict(row)


def get_history(limit=20):
    """
    Fetch the last N sensor readings ordered by time ascending
    (for chart display, oldest first).
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM (
            SELECT * FROM sensor_readings
            ORDER BY id DESC
            LIMIT ?
        ) ORDER BY id ASC
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


# Initialize the table on import
init_db()

if __name__ == "__main__":
    print(f"[OK] Database initialized at {DB_PATH}")
    print(f"[OK] sensor_readings table ready.")