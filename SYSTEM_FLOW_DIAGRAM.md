# Smart Heart Monitoring System — Complete Flow Diagram

## System Architecture Overview

```mermaid
graph TD
    A["🫀 ESP32-S3 Firmware<br/>Every 5 seconds"] --> B["Sensor Data Collection"]
    
    B --> B1["MAX30102<br/>HeartRate bpm<br/>SpO₂ %"]
    B --> B2["MAX30205<br/>Temperature °C"]
    B --> B3["MPU6050<br/>Activity Level"]
    B --> B4["FSR402<br/>Pressure Score 0-100"]
    B --> B5["Fixed Constant<br/>EDA_Moisture 5.0"]
    
    B1 --> C["📦 Build JSON Payload"]
    B2 --> C
    B3 --> C
    B4 --> C
    B5 --> C
    
    C --> D["🌐 HTTP POST<br/>to Flask API<br/>127.0.0.1:5000/sensor_data"]
    
    D --> E["Flask API Server<br/>smart-heart-monitor/api.py"]
    
    E --> E1["Parse JSON<br/>Validate Fields"]
    E1 --> E2["Extract Sensor Values<br/>HeartRate, SpO2, Temp,<br/>EDA_Moisture, Pressure_Score"]
    
    E2 --> F["🤖 ML Prediction Engine<br/>predict.py"]
    
    F --> F1["Load Model<br/>heart_monitor.pkl<br/>Random Forest Classifier"]
    F1 --> F2["Load Scaler<br/>scaler.pkl<br/>Feature Normalization"]
    F2 --> F3["Build Feature Vector<br/>in Correct Order"]
    
    F3 --> F4["Model Predict"]
    F4 --> F5["Get Prediction Code<br/>0=Normal<br/>1=Warning<br/>2=Critical"]
    
    F5 --> F6["Calculate Confidence<br/>predict_proba max"]
    
    F6 --> G["📊 Map to Status"]
    G --> G1["Status: Normal ✅<br/>Code: 0"]
    G --> G2["Status: Warning ⚠️<br/>Code: 1"]
    G --> G3["Status: Critical 🚨<br/>Code: 2"]
    
    G1 --> H["💾 Database Storage<br/>database.py"]
    G2 --> H
    G3 --> H
    
    H --> H1["Insert into sensor_readings<br/>SQLite Table"]
    H1 --> H2["Store:<br/>• Sensor Values<br/>• Prediction Status<br/>• Confidence Score<br/>• Timestamp"]
    
    H2 --> I["✅ Return Response<br/>to ESP32"]
    I --> I1["JSON Response:<br/>id, status, status_code,<br/>confidence, timestamp"]
    
    I1 --> J["🌐 Web Dashboard<br/>Auto-Refresh Every 5s"]
    
    J --> K["Fetch Latest Data<br/>GET /api/latest"]
    J --> L["Fetch History<br/>GET /api/history?n=20"]
    
    K --> M["Display Real-Time Data"]
    L --> M
    
    M --> M1["Status Banner<br/>Normal/Warning/Critical"]
    M --> M2["6 Sensor Cards<br/>Live Values"]
    M --> M3["2 Chart.js Charts<br/>HeartRate & SpO2 History"]
    M --> M4["Recent Readings Table<br/>Last 20 Records"]
    
    style A fill:#ff6b6b
    style E fill:#4ecdc4
    style F fill:#45b7d1
    style H fill:#96ceb4
    style J fill:#ffeaa7
    style M fill:#dfe6e9
```

---

## Data Flow Sequence Diagram

```mermaid
sequenceDiagram
    participant ESP32 as ESP32-S3 Device
    participant API as Flask API
    participant MODEL as ML Model
    participant DB as SQLite DB
    participant Dashboard as Web Browser
    
    ESP32 ->> ESP32: Collect sensor data<br/>every 5 seconds
    ESP32 ->> API: POST /sensor_data<br/>JSON payload
    
    API ->> API: Parse & validate<br/>sensor readings
    
    API ->> MODEL: predict_single(sensor_dict)
    MODEL ->> MODEL: Load model<br/>& scaler
    MODEL ->> MODEL: Build feature vector
    MODEL ->> MODEL: ML predict<br/>+ calculate confidence
    MODEL ->> API: Return: prediction,<br/>code, confidence
    
    API ->> DB: insert_reading()<br/>Store in DB
    DB ->> DB: Write to<br/>sensor_readings table
    DB ->> API: Return row_id
    
    API ->> ESP32: HTTP 201<br/>Response
    
    Dashboard ->> API: GET /api/latest<br/>every 5 seconds
    API ->> DB: get_latest_reading()
    DB ->> API: Return latest record
    API ->> Dashboard: JSON with<br/>sensor values & status
    
    Dashboard ->> API: GET /api/history?n=20
    API ->> DB: get_history(limit=20)
    DB ->> API: Return last 20 records
    API ->> Dashboard: JSON array
    
    Dashboard ->> Dashboard: Update charts<br/>& cards
    Dashboard ->> Dashboard: Render UI<br/>with status banner
```

---

## API Endpoints Reference

```mermaid
graph LR
    ESP["📱 ESP32"] -->|"POST /sensor_data<br/>5sec interval"| API["🌐 Flask API<br/>Port 5000"]
    
    API -->|"GET /dashboard"| DASH["📊 Web Dashboard"]
    API -->|"GET /api/latest"| DASH
    API -->|"GET /api/history?n=20"| DASH
    
    API -->|"POST /predict"| PRED["🤖 Prediction Only<br/>No DB Storage"]
    API -->|"GET /health"| HEALTH["✅ Health Check"]
    API -->|"POST /sensor_data"| STORE["💾 Store + Predict"]
    
    STORE -->|"Read/Write"| DB["🗄️ SQLite<br/>sensor_readings"]
    
    style API fill:#4ecdc4
    style DASH fill:#ffeaa7
    style PRED fill:#45b7d1
    style DB fill:#96ceb4
```

---

## Classification Logic

```mermaid
graph TD
    PRED["🤖 Model Prediction"] --> CLASS["Classification Result"]
    
    CLASS --> C0["✅ NORMAL<br/>Code: 0<br/>Healthy Vitals"]
    CLASS --> C1["⚠️ WARNING<br/>Code: 1<br/>Slightly Abnormal<br/>Monitor Closely"]
    CLASS --> C2["🚨 CRITICAL<br/>Code: 2<br/>Dangerous<br/>Immediate Attention"]
    
    C0 --> DISP["Display on<br/>Dashboard"]
    C1 --> DISP
    C2 --> DISP
    
    DISP --> UI["UI Updates:<br/>• Status Banner Color<br/>• Alert Notification<br/>• Chart Highlighting"]
    
    style C0 fill:#90ee90
    style C1 fill:#ffa500
    style C2 fill:#ff6b6b
    style UI fill:#dfe6e9
```

---

## File Structure & Responsibilities

```mermaid
graph TD
    ROOT["heart_monitoring_system/"]
    
    ROOT --> APP["app.py<br/>Launcher/Entry Point"]
    ROOT --> README["README.md<br/>Documentation"]
    
    ROOT --> SHM["📁 smart-heart-monitor/"]
    SHM --> API["api.py<br/>Flask Server<br/>Routes & Endpoints"]
    SHM --> DB["database.py<br/>SQLite Operations<br/>CRUD Functions"]
    SHM --> PREDICT["predict.py<br/>ML Prediction<br/>Model Loading"]
    SHM --> TRAIN["train.py<br/>Model Training<br/>Optional"]
    SHM --> MODELS["📁 models/<br/>heart_monitor.pkl<br/>scaler.pkl"]
    SHM --> DATASET["📁 dataset/<br/>Training Data"]
    
    ROOT --> ESP["📁 esp32_firmware/"]
    ESP --> MAIN["src/main.cpp<br/>Sensor Reading<br/>WiFi & HTTP POST"]
    ESP --> PLATFORMIO["platformio.ini<br/>Project Config"]
    
    ROOT --> TEMPLATES["📁 templates/"]
    TEMPLATES --> DASHBOARD["dashboard.html<br/>UI Template"]
    
    ROOT --> STATIC["📁 static/"]
    STATIC --> JS["dashboard.js<br/>Auto-Refresh Logic<br/>Chart.js Integration"]
    STATIC --> CSS["style.css<br/>Dark Theme Styling"]
    
    ROOT --> DB_FILE["database.db<br/>SQLite Database<br/>Auto-created"]
    
    style API fill:#4ecdc4
    style DB fill:#96ceb4
    style PREDICT fill:#45b7d1
    style MAIN fill:#ff6b6b
    style DASHBOARD fill:#ffeaa7
```

---

## Real-Time Dashboard Update Cycle

```mermaid
graph TD
    START["Browser Opens<br/>http://127.0.0.1:5000/dashboard"]
    
    START --> RENDER["Render dashboard.html<br/>Load CSS & JS"]
    
    RENDER --> LOOP["JavaScript Interval Loop<br/>every 5000ms"]
    
    LOOP --> FETCH1["Fetch /api/latest"]
    LOOP --> FETCH2["Fetch /api/history?n=20"]
    
    FETCH1 --> PROCESS1["Process Latest<br/>Reading Data"]
    FETCH2 --> PROCESS2["Process History<br/>Data for Charts"]
    
    PROCESS1 --> UPDATE1["Update Sensor Cards<br/>Display Values"]
    PROCESS2 --> UPDATE2["Update Chart.js<br/>Charts"]
    
    PROCESS1 --> STATUS["Check Status Code"]
    STATUS --> BANNER["Update Status Banner<br/>Color & Text"]
    
    UPDATE1 --> UPDATE2
    UPDATE2 --> BANNER
    
    BANNER --> TABLE["Update Recent<br/>Readings Table"]
    
    TABLE --> LOOP
    
    style LOOP fill:#ffeaa7
    style UPDATE1 fill:#dfe6e9
    style BANNER fill:#ff6b6b
```

---

## Hardware Sensor Connections (ESP32-S3)

```mermaid
graph LR
    ESP["ESP32-S3<br/>Microcontroller"]
    
    MAX30102["MAX30102<br/>Pulse Ox Sensor"]
    MAX30205["MAX30205<br/>Temperature Sensor"]
    MPU6050["MPU6050<br/>Accelerometer/Gyro"]
    FSR402["FSR402<br/>Pressure Sensor"]
    
    ESP -->|"I2C Bus<br/>SDA=GPIO8<br/>SCL=GPIO9"| MAX30102
    ESP -->|"I2C Bus<br/>Shared"| MAX30205
    ESP -->|"I2C Bus<br/>Shared"| MPU6050
    ESP -->|"ADC1_CH0<br/>GPIO1"| FSR402
    
    MAX30102 -->|"HeartRate bpm<br/>SpO2 %"| DATA1["Sensor Readings"]
    MAX30205 -->|"Temperature °C"| DATA1
    MPU6050 -->|"Activity Level"| DATA1
    FSR402 -->|"Pressure Score<br/>0-100"| DATA1
    
    DATA1 -->|"Every 5s"| JSON["Build JSON"]
    JSON -->|"HTTP POST"| API["Flask API<br/>127.0.0.1:5000"]
    
    style MAX30102 fill:#ff6b6b
    style MAX30205 fill:#ff6b6b
    style MPU6050 fill:#ff6b6b
    style FSR402 fill:#ff6b6b
    style API fill:#4ecdc4
```

---

## Error Handling & Recovery

```mermaid
graph TD
    REQ["Incoming Request"]
    
    REQ --> JSON_CHECK{"Valid JSON?"}
    JSON_CHECK -->|No| ERR1["400 Bad Request<br/>Invalid JSON"]
    JSON_CHECK -->|Yes| FIELD_CHECK{"Required Fields<br/>Present?"}
    
    FIELD_CHECK -->|No| ERR2["400 Bad Request<br/>Missing Fields"]
    FIELD_CHECK -->|Yes| MODEL_CHECK{"Model<br/>Loaded?"}
    
    MODEL_CHECK -->|No| ERR3["500 Server Error<br/>Model not loaded<br/>Run train.py"]
    MODEL_CHECK -->|Yes| PREDICT["Run Prediction"]
    
    PREDICT --> PRED_OK{"Prediction<br/>Success?"}
    PRED_OK -->|Error| ERR4["500 Server Error<br/>Prediction Failed"]
    PRED_OK -->|Success| DB_INSERT["Insert into DB"]
    
    DB_INSERT --> DB_OK{"DB Write<br/>Success?"}
    DB_OK -->|Error| ERR5["500 Server Error<br/>DB Write Failed"]
    DB_OK -->|Success| RETURN["201 Created<br/>Return Response"]
    
    ERR1 --> CLIENT["Return Error<br/>to Client"]
    ERR2 --> CLIENT
    ERR3 --> CLIENT
    ERR4 --> CLIENT
    ERR5 --> CLIENT
    RETURN --> CLIENT
    
    style RETURN fill:#90ee90
    style CLIENT fill:#dfe6e9
    style ERR1 fill:#ff6b6b
    style ERR2 fill:#ff6b6b
    style ERR3 fill:#ff6b6b
    style ERR4 fill:#ff6b6b
    style ERR5 fill:#ff6b6b
```

---

## System Startup Sequence

```mermaid
graph TD
    START["Start Python Server<br/>python api.py"]
    
    START --> SYS_PATH["Setup sys.path<br/>Add smart-heart-monitor dir"]
    
    SYS_PATH --> IMPORT_DB["Import database.py"]
    IMPORT_DB --> DB_INIT["Call init_db()<br/>Create sensor_readings table"]
    
    IMPORT_DB --> IMPORT_PRED["Import predict.py"]
    IMPORT_PRED --> MODEL_CHECK["Check if model exists<br/>models/heart_monitor.pkl"]
    
    MODEL_CHECK -->|Not Found| WARN["[WARNING] Model not found<br/>Run train.py first"]
    MODEL_CHECK -->|Found| LOAD["Load model & scaler"]
    LOAD --> OK["[OK] Model loaded"]
    
    WARN --> RUN_SERVER["Create Flask App"]
    OK --> RUN_SERVER
    
    RUN_SERVER --> TEMPLATE["Setup template folder<br/>templates/"]
    TEMPLATE --> STATIC["Setup static folder<br/>static/"]
    STATIC --> REGISTER["Register all routes<br/>/, /dashboard, /api/*"]
    
    REGISTER --> START_SERVER["Start Flask server<br/>http://127.0.0.1:5000"]
    START_SERVER --> READY["✅ Ready for requests"]
    
    style OK fill:#90ee90
    style WARN fill:#ffa500
    style READY fill:#90ee90
```

---

## Key Performance Metrics

| Component | Timing | Performance |
|-----------|--------|-------------|
| **Sensor Reading Interval** | 5 seconds | ESP32 collects every 5s |
| **API Response Time** | < 500ms | Prediction + DB write |
| **Dashboard Refresh** | 5 seconds | Auto-refresh via JS interval |
| **Model Prediction** | < 100ms | Random Forest inference |
| **Database Write** | < 50ms | SQLite INSERT |
| **JSON Parsing** | < 10ms | Flask request handling |

---

## Technology Stack

```
┌─────────────────────────────────────────────┐
│           Hardware Layer                    │
├─────────────────────────────────────────────┤
│ • ESP32-S3 Microcontroller                  │
│ • MAX30102 (Heart Rate & SpO2)              │
│ • MAX30205 (Temperature)                    │
│ • MPU6050 (Accelerometer)                   │
│ • FSR402 (Pressure Sensor)                  │
└─────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────┐
│        Communication Layer                  │
├─────────────────────────────────────────────┤
│ • WiFi (2.4 GHz)                            │
│ • HTTP REST API                             │
│ • JSON Data Format                          │
└─────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────┐
│       Backend/Server Layer                  │
├─────────────────────────────────────────────┤
│ • Flask (Python Web Framework)              │
│ • Scikit-learn (Machine Learning)           │
│ • Random Forest (Classification Model)      │
│ • SQLite (Database)                         │
│ • Joblib (Model Serialization)              │
└─────────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────────┐
│       Frontend/Dashboard Layer              │
├─────────────────────────────────────────────┤
│ • HTML5 (Structure)                         │
│ • CSS3 (Styling - Dark Theme)               │
│ • JavaScript (Interactivity)                │
│ • Chart.js (Data Visualization)             │
│ • Auto-refresh every 5 seconds              │
└─────────────────────────────────────────────┘
```

---

## Summary

This Smart Heart Monitoring System operates as a **real-time IoT health monitoring platform**:

1. **Data Collection**: ESP32-S3 reads 5 sensors every 5 seconds
2. **Transmission**: Sends JSON via HTTP POST to Flask API
3. **Processing**: API validates, predicts health status using ML model
4. **Storage**: Results stored in SQLite with timestamp
5. **Visualization**: Web dashboard auto-updates every 5 seconds showing:
   - Real-time sensor values
   - Health status (Normal/Warning/Critical)
   - Historical charts
   - Recent readings table

The system provides immediate insights into heart health with confidence scores for each prediction.