<<<<<<< HEAD
# 🫀
 Smart Heart Monitor — Real-Time Dashboard

A complete end-to-end heart monitoring system with ESP32-S3 sensors, a Flask ML prediction API, a real-time web dashboard, and SQLite data persistence.

## 📋 Architecture

```
ESP32-S3 Sensors (every 5s)
  ├── MAX30102 → HeartRate (bpm), SpO₂ (%)
  ├── MAX30205 → Temperature (°C)
  ├── MPU6050  → Activity Level (0–1)
  └── FSR402   → Pressure Score (0–100)
       │
       │  HTTP POST JSON
       ▼
Flask API (http://127.0.0.1:5000)
  ├── POST /sensor_data → predict & store in DB
  ├── GET  /latest      → most recent reading
  ├── GET  /history     → last N readings for charts
  └── GET  /dashboard   → live browser dashboard
       │
       ▼
SQLite Database (database.db)
       │
       ▼
Web Dashboard (auto-refreshes every 5s)
  ├── Status Banner (Normal / Warning / Critical)
  ├── 6 Sensor Cards (live values)
  ├── 2 Chart.js Line Charts (history)
  └── Recent Readings Table
=======
# Smart Heart Monitor — How to Run

---

## 1. Open Command Prompt

- **Windows:** Press `Win + R`, type `cmd`, press Enter
- **Mac:** Open "Terminal" from Applications
- **Linux:** Ctrl + Alt + T

---

## 2. Go to the project folder

```
cd C:\Users\Hp\OneDrive\Desktop\smart-heart-monitor
>>>>>>> d7b65a73b51ae5a59d6e375827e380b615b84900
```

---

<<<<<<< HEAD
## 🚀 Quick Start (Run the Dashboard)

### 1. Prerequisites

Install Python packages (one time only):

```cmd
pip install flask requests joblib scikit-learn numpy pandas
```

### 2. Start the Flask Server

```cmd
python smart-heart-monitor\api.py
```

You should see:
```
[OK] Model loaded successfully.
Starting Smart Heart Monitor on http://127.0.0.1:5000/dashboard
 * Running on http://127.0.0.1:5000
```

**Keep this terminal running.** The server stays on.

### 3. Open the Dashboard

Open your browser and go to:

```
http://127.0.0.1:5000/dashboard
```

You'll see a dark-themed dashboard with:
- ❤️ Real-time sensor cards
- 🟢 Status banner (Normal / Warning / Critical)
- 📈 History charts (update every 5 seconds)
- 📊 Recent readings table

---

## 🧪 Testing with Simulated Data

Without the ESP32 hardware, you can send test data using `curl`.

Open a **second terminal** and run these commands:

### Normal reading:
```cmd
curl -X POST http://127.0.0.1:5000/sensor_data -H "Content-Type: application/json" -d "{\"HeartRate\":72,\"SpO2\":97,\"Temperature\":36.5,\"Pressure_Score\":15,\"Activity_Level\":0.02}"
```

### Warning reading:
```cmd
curl -X POST http://127.0.0.1:5000/sensor_data -H "Content-Type: application/json" -d "{\"HeartRate\":100,\"SpO2\":91,\"Temperature\":37.8,\"Pressure_Score\":50,\"Activity_Level\":0.3}"
```

### Critical reading:
```cmd
curl -X POST http://127.0.0.1:5000/sensor_data -H "Content-Type: application/json" -d "{\"HeartRate\":130,\"SpO2\":82,\"Temperature\":39.5,\"Pressure_Score\":85,\"Activity_Level\":0.5}"
```

**Refresh the dashboard after each POST** to see the values change.

---

## 📡 Deploying the ESP32-S3 Firmware

### 1. Open the firmware project

- Open VS Code
- **File → Open Folder** → select the `esp32_firmware` folder
- PlatformIO will auto-detect the project

### 2. Edit WiFi credentials

Open `src/main.cpp` and change these lines:

```cpp
const char* WIFI_SSID     = "YOUR_WIFI_SSID";      // ← your WiFi name
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";   // ← your WiFi password
```

### 3. Set the API URL

Find your computer's local IP:

```cmd
ipconfig
```

Look for `IPv4 Address` (e.g., `192.168.1.100`).

Then update `API_URL` in `main.cpp`:

```cpp
const char* API_URL = "http://192.168.1.100:5000/sensor_data";  // ← your PC's IP
```

### 4. Upload to ESP32-S3

- Connect your ESP32-S3 via USB
- In VS Code, click **→ (Upload)** in the PlatformIO bottom toolbar
- The ESP32 will start posting sensor data every 5 seconds

### 5. Watch live data

Open `http://127.0.0.1:5000/dashboard` — it will auto-update with real sensor values.

---

## 🔌 API Endpoints Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/dashboard` | Real-time web dashboard |
| `POST` | `/sensor_data` | Submit sensor reading → get prediction |
| `GET` | `/latest` | Most recent reading + prediction |
| `GET` | `/history?n=20` | Last N readings (for charts) |
| `GET` | `/health` | API health check |
| `POST` | `/predict` | Prediction only (no DB storage) |

### POST `/sensor_data` JSON format:

```json
{
  "HeartRate": 72.0,
  "SpO2": 97.0,
  "Temperature": 36.5,
  "Pressure_Score": 15.0,
  "EDA_Moisture": 5.0,
  "Activity_Level": 0.02
}
```

> `EDA_Moisture` and `Activity_Level` are optional — defaults are `5.0` and `0.0`.

---

## 📁 Project Structure

```
heart_monitoring_system/
├── app.py                          # Launcher (imports api.py)
├── database.db                     # SQLite database (auto-created)
├── README.md                       # ← you are here
│
├── smart-heart-monitor/
│   ├── api.py                      # Flask API + dashboard routes
│   ├── database.py                 # SQLite helper (sensor_readings table)
│   ├── predict.py                  # ML model prediction logic
│   ├── train.py                    # Model training script
│   ├── models/
│   │   ├── heart_monitor.pkl       # Trained Random Forest model
│   │   └── scaler.pkl              # Feature scaler
│   └── dataset/
│       └── Smart_Heart_Monitoring Dataset.csv
│
├── templates/
│   └── dashboard.html              # Dashboard UI template
│
├── static/
│   ├── dashboard.js                # Chart.js auto-refresh logic
│   └── style.css                   # Dashboard styling
│
└── esp32_firmware/
    ├── platformio.ini              # PlatformIO config
    └── src/
        └── main.cpp                # ESP32 sensor firmware
```

---

## 🛠️ Troubleshooting

### "Address already in use" when starting
The server is already running. Go to `http://127.0.0.1:5000/dashboard`.


### "Model not found" error
Run this first to train the model:
```cmd
cd smart-heart-monitor && python train.py
```

### Dashboard shows "Waiting for data..."
No readings in the database yet. Send a test POST (see **Testing** section above).

### ESP32 can't connect to WiFi
- Check SSID and password in `main.cpp`
- Make sure the ESP32-S3 is within range
- Use **2.4 GHz WiFi** (ESP32 doesn't support 5 GHz)


---

## 📊 Classification

The ML model classifies readings into:

| Status | Code | Description |
|--------|------|-------------|
| **Normal** ✅ | 0 | Healthy vitals |
| **Warning** ⚠️ | 1 | Slightly abnormal — monitor |
| **Critical** 🚨 | 2 | Dangerous — immediate attention |
=======
## 3. Install packages

```
pip install -r requirements.txt
```

Wait for it to finish. No red errors = success.

---

## 4. Train the model

```
python train.py
```

Takes 10–30 seconds. You'll see all 8 phases complete and end with:

```
[COMPLETE] train.py finished -- all 8 phases done.
```

This creates the model file, charts, and evaluation report.

---

## 5. Test a single prediction

```
python predict.py
```

Expected output:

```
Prediction:
  Status (code) : 2
  Status (label): Critical
  Confidence     : 100.00%
```

---

## 6. Run demo with random readings

```
python -m src.demo_sensor
```

Generates 5 sets of random sensor readings and shows what the model predicts for each.

For more samples:

```
python -m src.demo_sensor --samples 10
```

---

## 7. Start the web API

```
python api.py
```

You'll see:

```
* Running on http://127.0.0.1:5000
```

Keep this terminal open. Open a **new Command Prompt** window for the next step.

---

## 8. Test the API

In the new terminal, type:

```
curl -X POST http://127.0.0.1:5000/predict -H "Content-Type: application/json" -d "{\"HeartRate\":120,\"SpO2\":89,\"Temperature\":38.7,\"EDA_Moisture\":8,\"Pressure_Score\":75}"
```

Expected response:

```json
{"confidence":1.0,"status":"Critical","status_code":2}
```

**To stop the API:** Go back to the first terminal and press **Ctrl + C**.

**To visit the home page:** Open your browser and go to `http://127.0.0.1:5000/`

---

## 9. Where to find results

| Item | Location |
|------|----------|
| Charts (7 images) | `reports/plots/` folder |
| Evaluation report | `reports/evaluation_report.txt` |
| Trained model | `models/heart_monitor.pkl` |

---

## 10. Troubleshooting

| Problem | Solution |
|---------|----------|
| `'python' is not recognized` | Install Python 3.9+ and check "Add to PATH" |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again |
| `FileNotFoundError: models/heart_monitor.pkl` | Run `python train.py` first |
| `Address already in use` (port 5000) | Port is busy. Kill old process or change port: `set PORT=5001 && python api.py` |
| `Method Not Allowed` on /predict | You're using a browser. `/predict` only accepts POST requests via curl (Step 8) |
>>>>>>> d7b65a73b51ae5a59d6e375827e380b615b84900
