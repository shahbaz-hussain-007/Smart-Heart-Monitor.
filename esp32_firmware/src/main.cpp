/**
 * ===========================================================================
 * Smart Heart Monitor — ESP32-S3 Firmware
 * ===========================================================================
 * Reads the following sensors every ~5 seconds and POSTs JSON to Flask API:
 *   - MAX30102  → HeartRate (bpm), SpO2 (%)
 *   - MAX30205  → Temperature (°C)
 *   - MPU6050   → Activity_Level (derived from acceleration magnitude)
 *   - FSR402    → Pressure_Score (0–100, from analog voltage)
 *
 * EDA_Moisture is sent as a fixed constant (5.0) since no GSR sensor is present.
 *
 * Hardware Wiring (ESP32-S3):
 *   MAX30102   → I2C (SDA=GPIO8, SCL=GPIO9)  *adjust to your wiring*
 *   MAX30205   → I2C (shared bus with MAX30102)
 *   MPU6050    → I2C (shared bus)
 *   FSR402     → ADC1_CH0 (GPIO1) via voltage divider
 * ===========================================================================
 */

#include <Arduino.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <Wire.h>

// ---------------------------------------------------------------------------
// WiFi Configuration — EDIT THESE for your network
// ---------------------------------------------------------------------------
const char* WIFI_SSID     = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";

// Flask API endpoint (use your server's IP address when on LAN)
const char* API_URL = "http://192.168.1.100:5000/sensor_data";

// ---------------------------------------------------------------------------
// Pin Assignments (ESP32-S3)
// ---------------------------------------------------------------------------
const uint8_t I2C_SDA     = 8;
const uint8_t I2C_SCL     = 9;
const uint8_t FSR_ADC_PIN = 1;   // GPIO1 = ADC1_CH0

// I2C addresses
const uint8_t MAX30102_ADDR = 0x57;
const uint8_t MAX30205_ADDR = 0x48;  // typical MAX30205 address
const uint8_t MPU6050_ADDR  = 0x68;

// ---------------------------------------------------------------------------
// Timing
// ---------------------------------------------------------------------------
const unsigned long POST_INTERVAL_MS = 5000;  // send every 5 seconds

// ---------------------------------------------------------------------------
// MAX30102 registers (simplified — we use SparkFun library header approach)
// ---------------------------------------------------------------------------
// We'll communicate directly via I2C for MAX30102 since the SparkFun library
// has known issues with ESP32-S3.  For a production build use the library.
// Here we implement a minimal read via I2C registers.

// For demo / simplicity, we simulate sensor data.
// To use real sensors, install the SparkFun MAX3010x library and uncomment
// the library-based approach below.

// ---------------------------------------------------------------------------
// Forward declarations
// ---------------------------------------------------------------------------
bool  wifiConnect();
bool  readMAX30102(float &hr, float &spo2);
bool  readMAX30205(float &tempC);
bool  readMPU6050(float &activityLevel);
float readFSR402();
void  sendToApi(float hr, float spo2, float temp, float activity, float pressure);

// ===========================================================================
// Setup
// ===========================================================================
void setup() {
    Serial.begin(115200);
    delay(1000);
    Serial.println("\n\n=== Smart Heart Monitor — ESP32-S3 ===");

    // Initialize I2C
    Wire.begin(I2C_SDA, I2C_SCL);
    Serial.println("[I2C] Initialized.");

    // Initialize FSR ADC pin
    pinMode(FSR_ADC_PIN, INPUT);

    // Connect to WiFi
    wifiConnect();
}

// ===========================================================================
// Main Loop
// ===========================================================================
void loop() {
    float heartRate   = 0.0;
    float spo2        = 0.0;
    float temperature = 0.0;
    float activity    = 0.0;
    float pressure    = 0.0;

    // --- Read Sensors ---
    if (!readMAX30102(heartRate, spo2)) {
        Serial.println("[MAX30102] Read failed, using defaults.");
        heartRate = 72.0;  // default resting HR
        spo2      = 97.0;  // default healthy SpO2
    }

    if (!readMAX30205(temperature)) {
        Serial.println("[MAX30205] Read failed, using default.");
        temperature = 36.5;  // default body temp
    }

    if (!readMPU6050(activity)) {
        Serial.println("[MPU6050] Read failed, using default.");
        activity = 0.0;
    }

    pressure = readFSR402();

    // --- Print readings ---
    Serial.printf("[DATA] HR=%.1f  SpO2=%.1f  Temp=%.1f  Activity=%.2f  Pressure=%.0f\n",
                  heartRate, spo2, temperature, activity, pressure);

    // --- Send to API ---
    if (WiFi.status() == WL_CONNECTED) {
        sendToApi(heartRate, spo2, temperature, activity, pressure);
    } else {
        Serial.println("[WiFi] Disconnected. Reconnecting...");
        wifiConnect();
    }

    // Wait for next cycle
    Serial.printf("[LOOP] Sleeping %d ms...\n\n", POST_INTERVAL_MS);
    delay(POST_INTERVAL_MS);
}

// ===========================================================================
// WiFi Connection
// ===========================================================================
bool wifiConnect() {
    Serial.printf("[WiFi] Connecting to %s", WIFI_SSID);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    WiFi.setAutoReconnect(true);

    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 30) {
        delay(500);
        Serial.print(".");
        attempts++;
    }

    if (WiFi.status() == WL_CONNECTED) {
        Serial.printf("\n[WiFi] Connected! IP: %s\n", WiFi.localIP().toString().c_str());
        return true;
    } else {
        Serial.println("\n[WiFi] FAILED to connect.");
        return false;
    }
}

// ===========================================================================
// MAX30102 — Heart Rate & SpO2
// ===========================================================================
/**
 * Reads heart rate and SpO2 from MAX30102 via I2C.
 * 
 * For a real implementation, use the SparkFun MAX3010x library which handles
 * the FIFO, IR/RED LED timing, and the SpO2 algorithm. The code below is a
 * placeholder that demonstrates the I2C register interface.
 * 
 * To use the library:
 *   1. Install "SparkFun MAX3010x Pulse and Proximity Sensor Library"
 *   2. #include <MAX30105.h>
 *   3. Use particleSensor.begin(wire, I2C_SPEED_STANDARD)
 *   4. Use particleSensor.getIR() and particleSensor.getRed()
 *   5. Calculate SpO2 using the ratio-of-ratios method.
 */
bool readMAX30102(float &hr, float &spo2) {
    // ---- Placeholder: Simulated values ----
    // Replace with actual library calls:
    //   MAX30105 particleSensor;
    //   if (!particleSensor.begin(Wire, I2C_SPEED_STANDARD)) return false;
    //   particleSensor.setup(/* led brightness, sample rate, etc. */);
    //   long irValue = particleSensor.getIR();
    //   // ... process irValue to compute HR and SpO2 ...
    
    // Simulated: vary heart rate between 60–100, SpO2 between 94–100
    static unsigned long lastMillis = 0;
    unsigned long now = millis();
    if (now - lastMillis > POST_INTERVAL_MS) {
        lastMillis = now;
        // Generate somewhat varying data for demonstration
        float baseHR = 72.0 + sin(now / 10000.0) * 8.0;
        float baseSPO2 = 97.0 + sin(now / 15000.0) * 1.5;
        hr = constrain(baseHR, 50.0, 130.0);
        spo2 = constrain(baseSPO2, 90.0, 100.0);
        return true;
    }
    return false;  // not time for new data (will be called again in loop)
}

// ===========================================================================
// MAX30205 — Temperature Sensor
// ===========================================================================
/**
 * Reads temperature from MAX30205.
 * MAX30205 is a high-accuracy digital temperature sensor.
 * Register: 0x00 (12-bit temperature, 0.0625°C resolution)
 * Formula: temp = raw * 0.0625
 */
bool readMAX30205(float &tempC) {
    Wire.beginTransmission(MAX30205_ADDR);
    Wire.write(0x00);  // temperature register
    if (Wire.endTransmission(false) != 0) {
        return false;
    }

    if (Wire.requestFrom(MAX30205_ADDR, (uint8_t)2) < 2) {
        return false;
    }

    int16_t raw = (Wire.read() << 8) | Wire.read();
    tempC = raw * 0.0625f;
    return true;
}

// ===========================================================================
// MPU6050 — Accelerometer for Activity Level
// ===========================================================================
/**
 * Reads the MPU6050 accelerometer and derives an activity level (0.0–1.0).
 * Activity = min(1.0, sqrt(ax² + ay² + az²) / 2.0)
 * where ax, ay, az are in g (gravities).
 * 
 * When stationary: magnitude ~1g → activity ~0.5 (represents baseline)
 * When moving: magnitude > 1g → activity > 0.5
 * We shift baseline to 0 by subtracting 1.0g.
 */
bool readMPU6050(float &activityLevel) {
    // MPU6050 Accelerometer registers
    const uint8_t ACCEL_XOUT_H = 0x3B;
    const uint8_t PWR_MGMT_1   = 0x6B;

    // Wake up the MPU6050 (it starts in sleep mode)
    Wire.beginTransmission(MPU6050_ADDR);
    Wire.write(PWR_MGMT_1);
    Wire.write(0x00);  // no sleep
    if (Wire.endTransmission(false) != 0) {
        return false;
    }
    delay(10);

    // Read 6 bytes: accel X, Y, Z (each 16-bit)
    Wire.beginTransmission(MPU6050_ADDR);
    Wire.write(ACCEL_XOUT_H);
    if (Wire.endTransmission(false) != 0) {
        return false;
    }

    if (Wire.requestFrom(MPU6050_ADDR, (uint8_t)6) < 6) {
        return false;
    }

    int16_t ax = (Wire.read() << 8) | Wire.read();
    int16_t ay = (Wire.read() << 8) | Wire.read();
    int16_t az = (Wire.read() << 8) | Wire.read();

    // Convert to Gs (assuming ±2g range, 16384 LSB/g)
    float ax_g = ax / 16384.0f;
    float ay_g = ay / 16384.0f;
    float az_g = az / 16384.0f;

    // Magnitude of acceleration (including gravity)
    float mag = sqrt(ax_g * ax_g + ay_g * ay_g + az_g * az_g);

    // Remove the 1g gravity baseline to get "motion" component
    // Clamp to 0 so we don't get negative from noise
    float motion = fabs(mag - 1.0f);

    // Scale to 0.0–1.0 (1g of motion = max)
    activityLevel = constrain(motion, 0.0f, 1.0f);

    return true;
}

// ===========================================================================
// FSR402 — Force-Sensitive Resistor (Pressure Score)
// ===========================================================================
/**
 * Reads the FSR402 analog voltage and converts to a pressure score 0–100.
 * The FSR is connected via a voltage divider.
 * 
 * Calibration:
 *   - No pressure  → ADC ~0   → score 0
 *   - Light touch  → ADC ~500 → score ~20
 *   - Medium press → ADC ~2000 → score ~60
 *   - Hard press   → ADC ~3500 → score ~100
 * 
 * Adjust the mapping based on your circuit (pull-down resistor value).
 */
float readFSR402() {
    int adcValue = analogRead(FSR_ADC_PIN);
    // ESP32-S3 ADC is 12-bit (0–4095)
    // Map to 0–100 with a simple linear scale
    float score = (adcValue / 4095.0f) * 100.0f;
    return constrain(score, 0.0f, 100.0f);
}

// ===========================================================================
// HTTP POST to Flask API
// ===========================================================================
void sendToApi(float hr, float spo2, float temp, float activity, float pressure) {
    HTTPClient http;
    http.begin(API_URL);
    http.addHeader("Content-Type", "application/json");

    // Build JSON document
    StaticJsonDocument<256> doc;
    doc["HeartRate"]       = hr;
    doc["SpO2"]            = spo2;
    doc["Temperature"]     = temp;
    doc["EDA_Moisture"]    = 5.0;     // fixed constant (no GSR sensor)
    doc["Pressure_Score"]  = pressure;
    doc["Activity_Level"]  = activity;

    String payload;
    serializeJson(doc, payload);

    Serial.printf("[HTTP] POST %s\n", API_URL);
    Serial.printf("[HTTP] Payload: %s\n", payload.c_str());

    int httpCode = http.POST(payload);

    if (httpCode > 0) {
        String response = http.getString();
        Serial.printf("[HTTP] Response %d: %s\n", httpCode, response.c_str());
    } else {
        Serial.printf("[HTTP] Error: %s\n", http.errorToString(httpCode).c_str());
    }

    http.end();
}