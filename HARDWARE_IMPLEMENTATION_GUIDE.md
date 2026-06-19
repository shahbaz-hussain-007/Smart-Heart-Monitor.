# Smart Heart Monitoring System — Hardware Implementation Guide

## Table of Contents
1. [Bill of Materials (BOM)](#bill-of-materials)
2. [Hardware Overview](#hardware-overview)
3. [Detailed Wiring Diagram](#detailed-wiring-diagram)
4. [Sensor Specifications](#sensor-specifications)
5. [Circuit Schematics](#circuit-schematics)
6. [Power Supply Design](#power-supply-design)
7. [I2C Bus Configuration](#i2c-bus-configuration)
8. [Calibration Procedures](#calibration-procedures)
9. [Assembly Instructions](#assembly-instructions)
10. [Testing & Verification](#testing--verification)
11. [Troubleshooting Guide](#troubleshooting-guide)

---

## Bill of Materials

### Microcontroller & Development Board

| Item | Part Number | Quantity | Purpose | Estimated Cost |
|------|-------------|----------|---------|----------------|
| ESP32-S3 DevKit-C-1 | ESP32-S3-DevKitC-1 | 1 | Main microcontroller | $12-15 |
| USB-C Cable | Standard USB-C | 1 | Programming & Power | $2-3 |

### Sensors

| Sensor | Part Number | I2C Address | Qty | Purpose | Cost |
|--------|------------|------------|-----|---------|------|
| MAX30102 | MAX30102GTAB+ | 0x57 | Heart Rate & SpO2 | $8-12 |
| MAX30205 | MAX30205MTA+ | 0x48 | Temperature | $3-5 |
| MPU6050 | MPU-6050 | 0x68 | Accelerometer/Gyro | $2-4 |
| FSR402 | FSR402 | N/A (ADC) | Pressure Sensor | $4-6 |

### Passive Components

| Component | Value | Quantity | Purpose | Cost |
|-----------|-------|----------|---------|------|
| Pull-up Resistor | 4.7 kΩ | 4 | I2C bus pull-ups | $0.20 |
| Decoupling Capacitor | 100 nF | 4 | Sensor power supply | $0.30 |
| Decoupling Capacitor | 10 µF | 2 | Power supply smoothing | $0.20 |
| Voltage Divider (FSR) | 10 kΩ + 1 kΩ | 1 set | ADC scaling | $0.10 |

### Connectors & Wiring

| Item | Type | Quantity | Purpose | Cost |
|------|------|----------|---------|------|
| Breadboard | 400 holes | 1 | Prototyping | $2-3 |
| Jumper Wires | M-M, various | 30+ | Connections | $1-2 |
| JST-XH Connectors | 2.54mm pitch | 5 sets | Modular connections | $2 |

### Power Supply

| Item | Specification | Quantity | Purpose | Cost |
|------|---------------|----------|---------|------|
| Power Bank/USB Supply | 5V, 1A+ | 1 | Power source | $5-15 |
| AMS1117 Regulator | 3.3V | 1 | Voltage regulation | $0.30 |
| Micro USB Cable | 5V @ 1A | 1 | Power delivery | $1-2 |

### Optional Enclosure & PCB

| Item | Description | Quantity | Cost |
|------|-------------|----------|------|
| 3D Printed Case | Custom design | 1 | $5-20 |
| Custom PCB | Gerber files | 1 | $10-30 |

### Total Estimated Cost: **$45-95** (excluding optional items)

---

## Hardware Overview

```
┌────────────────────────────────────────────────────────────────────┐
│                                                                    │
│                     ESP32-S3 DevKit-C-1                           │
│                   (Main Microcontroller)                          │
│                                                                    │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │ GPIO Pins:                                                  │  │
│  │  • GPIO8  (SDA)  ──→ I2C Data Line                         │  │
│  │  • GPIO9  (SCL)  ──→ I2C Clock Line                        │  │
│  │  • GPIO1  (ADC1_CH0) ──→ FSR402 Analog Input              │  │
│  │  • GND    ──→ Ground Reference                             │  │
│  │  • 3V3    ──→ Power Supply (3.3V)                          │  │
│  │  • 5V     ──→ USB Power (if available)                     │  │
│  └─────────────────────────────────────────────────────────────┘  │
│                                                                    │
│  Connected Sensors via I2C Bus (SDA=GPIO8, SCL=GPIO9):           │
│  ├─ MAX30102 (Addr: 0x57) ──→ Heart Rate & SpO2                │
│  ├─ MAX30205 (Addr: 0x48) ──→ Temperature                       │
│  └─ MPU6050  (Addr: 0x68) ──→ Accelerometer (Activity Level)    │
│                                                                    │
│  Analog Input (ADC1_CH0 on GPIO1):                               │
│  └─ FSR402 via Voltage Divider ──→ Pressure Score               │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘
```

---

## Detailed Wiring Diagram

### I2C Bus Configuration (Shared Pullups)

```
        ESP32-S3
         ┌────┐
    GND  │    │ 3V3
         │    │
    SDA(8)   SCL(9)
         │    │
         ├────┴────────────────────────────┐
         │                                  │
      4.7kΩ                              4.7kΩ   (Pull-up Resistors)
         │                                  │
         ├──────┬──────┬──────┐────────────┴─────┐
         │      │      │      │                  │
      [MAX30102] [MAX30205] [MPU6050]         3V3 GND
      (0x57)    (0x48)    (0x68)
         │      │      │
        SDA    SDA    SDA
        SCL    SCL    SCL
        GND    GND    GND
        3V3    3V3    3V3
```

### Complete Wiring Pinout

```
╔═══════════════════════════════════════════════════════════════════╗
║                    ESP32-S3 to Sensor Wiring                      ║
╚═══════════════════════════════════════════════════════════════════╝

┌─────────────────────────────────────────────────────────────────┐
│ MAX30102 (Heart Rate & SpO2 Sensor)                             │
├─────────────────────────────────────────────────────────────────┤
│  I2C Address: 0x57                                              │
│  Pin 1 (GND)    ───────→ ESP32-S3 GND                          │
│  Pin 2 (SDA)    ───────→ ESP32-S3 GPIO8 (via 4.7k pull-up)     │
│  Pin 3 (SCL)    ───────→ ESP32-S3 GPIO9 (via 4.7k pull-up)     │
│  Pin 4 (3V3)    ───────→ ESP32-S3 3V3                          │
│  Pin 5 (IR LED) ───────→ Controlled by sensor IC              │
│  Pin 6 (RED LED)───────→ Controlled by sensor IC              │
│  Decoupling: 100nF capacitor between 3V3 and GND               │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ MAX30205 (Digital Temperature Sensor)                            │
├─────────────────────────────────────────────────────────────────┤
│  I2C Address: 0x48 (Default, configurable to 0x49-0x4F)         │
│  Pin 1 (GND)    ───────→ ESP32-S3 GND                          │
│  Pin 2 (SDA)    ───────→ ESP32-S3 GPIO8 (I2C Bus)              │
│  Pin 3 (SCL)    ───────→ ESP32-S3 GPIO9 (I2C Bus)              │
│  Pin 4 (V+)     ───────→ ESP32-S3 3V3                          │
│  Decoupling: 100nF capacitor between V+ and GND                │
│  Resolution: 12-bit (0.0625°C per LSB)                         │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ MPU6050 (6-Axis Accelerometer/Gyroscope)                        │
├─────────────────────────────────────────────────────────────────┤
│  I2C Address: 0x68 (Default, can be 0x69 with AD0=High)         │
│  Pin 1 (GND)    ───────→ ESP32-S3 GND                          │
│  Pin 2 (SDA)    ───────→ ESP32-S3 GPIO8 (I2C Bus)              │
│  Pin 3 (SCL)    ───────→ ESP32-S3 GPIO9 (I2C Bus)              │
│  Pin 4 (V+)     ───────→ ESP32-S3 3V3                          │
│  Pin 5 (AD0)    ───────→ GND (sets address to 0x68)            │
│  Decoupling: 100nF capacitor between V+ and GND                │
│  Note: Power down on startup, wake in setup() phase            │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ FSR402 (Force Sensitive Resistor) with Voltage Divider          │
├─────────────────────────────────────────────────────────────────┤
│  Analog Pin: GPIO1 (ADC1_CH0)                                  │
│  Configuration (Voltage Divider):                               │
│                                                                 │
│        3V3                                                      │
│         │                                                       │
│        ├─ FSR402 (R_pressure varies with force)               │
│         │                                                       │
│        ┌┴─────→ GPIO1 (ADC Input)                             │
│         │                                                       │
│        ├─ 1kΩ Resistor (R_fixed)                              │
│         │                                                       │
│        GND                                                      │
│                                                                 │
│  ADC Voltage Formula:                                          │
│    V_ADC = 3.3V × R_fixed / (FSR402 + R_fixed)                │
│    No Force:  ~0V (ADC ≈ 0)                                   │
│    Heavy Force: ~1.65V (ADC ≈ 2048 for 12-bit)               │
│                                                                 │
│  Decoupling: Optional 100nF capacitor at GPIO1 to GND         │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ Power Supply & Decoupling                                        │
├─────────────────────────────────────────────────────────────────┤
│  Main Power: USB 5V (via micro USB port)                        │
│  Regulated 3.3V: On-board AMS1117 or similar                    │
│  Decoupling Capacitors (at each sensor):                        │
│    • 100nF (0.1µF) capacitor: High-frequency noise filtering   │
│    • 10µF capacitor: Low-frequency supply ripple               │
│  Placement: As close as possible to VCC and GND pins           │
└─────────────────────────────────────────────────────────────────┘
```

---

## Sensor Specifications

### 1. MAX30102 — Pulse Oximetry & Heart Rate Sensor

**Specifications:**
```
Parameter                    Value              Unit
─────────────────────────────────────────────────────
Supply Voltage              2.7 to 5.0         V
Operating Current           10 (typical)       mA
I2C Address                 0x57 (default)     -
I2C Speed                   100-400            kHz
Heart Rate Range            30-254             bpm
SpO2 Range                  0-100              %
Accuracy (SpO2)             ±2                 %
IR Wavelength               880                nm
RED Wavelength              660                nm
Ambient Light Rejection     Yes                -
```

**Key Features:**
- Integrated photodiode and light source
- Programmable LED current (0-50 mA)
- 19-bit ADC resolution per channel
- FIFO buffer for up to 32 samples
- Low power consumption in standby

**I2C Registers (Key):**
```
0x00: Interrupt Status
0x02: Interrupt Enable
0x08: FIFO Write Pointer
0x09: Overflow Counter
0x0A: FIFO Read Pointer
0x0B: FIFO Data (Read raw IR/RED values)
0x0D: Mode Configuration (bits 0-2: IR/RED/HR mode)
0x0E: SPO2 Configuration (bits 0-3: Sample rate, bits 4-6: LED pulse width)
0x0F: LED1 Pulse Amplitude (IR current)
0x10: LED2 Pulse Amplitude (RED current)
```

**Configuration in Firmware:**
```cpp
// Expected initialization (using SparkFun library):
MAX30105 particleSensor;
particleSensor.begin(Wire, I2C_SPEED_STANDARD);
particleSensor.setup(60, 4, 2, 400, 411, 4096); // defaults
// Parameters: ledBrightness, sampleAverage, ledMode, 
//             sampleRate, pulseWidth, adcRange
```

### 2. MAX30205 — High-Accuracy Temperature Sensor

**Specifications:**
```
Parameter                    Value              Unit
─────────────────────────────────────────────────────
Supply Voltage              2.7 to 3.6         V (or 4.5-5.5V variants)
Operating Current           200                µA (typical)
I2C Address Range           0x48 to 0x4F       -
Temperature Range           -40 to +125        °C
Accuracy (0-50°C)           ±0.5               °C
Resolution                  12-bit             (0.0625°C/LSB)
Conversion Time             100                ms
I2C Speed                   100-400            kHz
```

**I2C Registers:**
```
0x00: Temperature (read-only, 12-bit)
0x01: Configuration
0x02: THIGH (Temperature High threshold)
0x03: TLOW (Temperature Low threshold)
```

**Temperature Register Format (0x00):**
```
Bit 15-4: Temperature value
Bit 3-0:  Fractional part (0.0625°C resolution)

Example: 0x1800 = 24.0°C
         0x1804 = 24.25°C (24 + 1*0.0625)
```

**Conversion Formula (in firmware):**
```cpp
int16_t raw = (Wire.read() << 8) | Wire.read();
float tempC = raw * 0.0625f;  // Each LSB = 0.0625°C
```

### 3. MPU6050 — 6-Axis IMU (Accelerometer + Gyroscope)

**Specifications:**
```
Parameter                      Value              Unit
──────────────────────────────────────────────────────
Supply Voltage                 3.0 to 3.5         V
Operating Current              3.5 (typical)      mA
I2C Address                    0x68 or 0x69       -
Accelerometer Range            ±2, ±4, ±8, ±16   g
Gyroscope Range                ±250 to ±2000      °/s
Accelerometer Resolution       16-bit             ADC
Gyroscope Resolution           16-bit             ADC
Accelerometer Sensitivity      16384 LSB/g (±2g)  (configurable)
Operating Temperature          -40 to +85         °C
I2C Clock Speed                100-400            kHz
```

**Key Registers:**
```
0x3B-0x40: Accelerometer output (X, Y, Z - 16-bit each)
0x41-0x46: Temperature output (16-bit)
0x47-0x4C: Gyroscope output (X, Y, Z - 16-bit each)
0x6B: Power Management 1
0x6C: Power Management 2
0x1A: Configuration (low-pass filter)
0x1B: Gyroscope Configuration (range select)
0x1C: Accelerometer Configuration (range select)
```

**Accelerometer Range & Sensitivity:**
```
Range Setting    Register Value    Sensitivity (LSB/g)
──────────────────────────────────────────────────────
±2g              0x00              16384
±4g              0x08              8192
±8g              0x10              4096
±16g             0x18              2048
```

**Acceleration Calculation (firmware):**
```cpp
// Raw reading from registers 0x3B, 0x3C (X-axis example)
int16_t ax_raw = (Wire.read() << 8) | Wire.read();
// For ±2g range: 16384 LSB/g
float ax_g = ax_raw / 16384.0f;  // acceleration in Gs

// Activity Level Derivation
float mag = sqrt(ax_g*ax_g + ay_g*ay_g + az_g*az_g);
float motion = fabs(mag - 1.0f);  // Remove 1g gravity
float activity = constrain(motion, 0.0f, 1.0f);
```

**Activity Level Interpretation:**
```
Value   Interpretation
─────────────────────────────────────────
0.0     Stationary (or near ±1g acceleration)
0.1-0.3 Light movement (slow walking)
0.3-0.6 Moderate movement (normal walking)
0.6-0.8 Vigorous movement (exercise/running)
0.8-1.0 Extreme movement
```

### 4. FSR402 — Force Sensitive Resistor

**Specifications:**
```
Parameter                      Value              Unit
──────────────────────────────────────────────────────
Force Sensing Range            0 to 10            kg (approximate)
Resistance No Load             > 1                MΩ
Resistance at 10 kg            ~10                kΩ
Actuation Force                > 0.2              kg
Response Time                  < 3                ms
Repeatability                  ±2%                -
Operating Temperature          -20 to +60         °C
```

**Resistance vs. Force Curve:**
```
Force (kg)    Resistance (kΩ)    Relative Pressure
────────────────────────────────────────────────
0.0           > 1000             0%
0.1           ~200               10%
0.5           ~50                40%
1.0           ~20                60%
2.0           ~10                75%
5.0           ~5                 90%
10.0          ~1                 100%
```

**Voltage Divider Circuit (in firmware):**
```
3V3
 │
 ├─ FSR402 (R_FSR changes with force)
 │
├─→ GPIO1 ADC (measures voltage here)
 │
 ├─ 1kΩ Resistor (R_fixed)
 │
GND

V_ADC = 3.3V × R_fixed / (R_FSR + R_fixed)

ADC Reading = (V_ADC / 3.3V) × 4095 (for 12-bit ADC)

Pressure Score (0-100) = (ADC_Value / 4095) × 100
```

**Calibration Values (from firmware observation):**
```
Scenario           ADC Value    Pressure Score
─────────────────────────────────────────────
No Touch           0-100        0-2%
Light Touch        300-700      7-17%
Medium Press       1500-2500    37-61%
Hard Press         3000-3500    73-85%
Maximum Force      3800-4095    93-100%
```

---

## Circuit Schematics

### Complete System Schematic

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Power Supply Section                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  USB 5V Power ────→ [Diode Protection] ────→ [AMS1117 3.3V]       │
│                                              │                     │
│                                         3V3 Supply                  │
│                                              │                     │
│                                    [10µF Capacitor]                │
│                                              │                     │
│                                            GND                      │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                    I2C Bus Pull-up Network                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  3V3 ──[4.7kΩ]──┬──→ GPIO8 (SDA)                                 │
│                 │                                                  │
│                 └─→ MAX30102 SDA, MAX30205 SDA, MPU6050 SDA       │
│                                                                     │
│  3V3 ──[4.7kΩ]──┬──→ GPIO9 (SCL)                                 │
│                 │                                                  │
│                 └─→ MAX30102 SCL, MAX30205 SCL, MPU6050 SCL       │
│                                                                     │
│  Note: Internal pull-ups on ESP32-S3 may be used instead          │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                    MAX30102 Sensor Block                             │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│                    ┌─────────────────┐                             │
│  3V3 ──[100nF]────┤VCC              │                             │
│         │         │                 │                             │
│        GND        │ MAX30102        │                             │
│                   │                 │                             │
│  GPIO8 ──────────┤SDA              │                             │
│  GPIO9 ──────────┤SCL              │ ──→ LEDs (IR & RED)          │
│  GND ────────────┤GND              │                             │
│                   │                 │                             │
│                   └─────────────────┘                             │
│                                                                     │
│  Decoupling: 100nF ceramic cap between VCC and GND               │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                    MAX30205 Sensor Block                             │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│                    ┌─────────────────┐                             │
│  3V3 ──[100nF]────┤V+               │                             │
│         │         │                 │                             │
│        GND        │ MAX30205        │ ──→ Temperature Output      │
│                   │                 │    (via I2C)                │
│  GPIO8 ──────────┤SDA              │                             │
│  GPIO9 ──────────┤SCL              │                             │
│  GND ────────────┤GND              │                             │
│  GND ────────────┤A0, A1, A2       │ (Sets I2C address)          │
│                   │                 │                             │
│                   └─────────────────┘                             │
│                                                                     │
│  Note: All address pins tied to GND for address 0x48             │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                    MPU6050 Sensor Block                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│                    ┌─────────────────┐                             │
│  3V3 ──[100nF]────┤VCC              │                             │
│         │         │                 │                             │
│        GND        │ MPU6050         │ ──→ Accel Data              │
│                   │                 │    ──→ Gyro Data            │
│  GPIO8 ──────────┤SDA              │    ──→ Temp Data            │
│  GPIO9 ──────────┤SCL              │                             │
│  GND ────────────┤GND              │                             │
│  GND ────────────┤AD0              │ (Sets I2C to 0x68)          │
│                   │                 │                             │
│                   └─────────────────┘                             │
│                                                                     │
│  Decoupling: 100nF ceramic cap between VCC and GND               │
│  Note: Internal oscillator, no external crystal needed           │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                 FSR402 Analog Circuit Block                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  3V3                                                               │
│   │                                                                │
│   └─────┬─────────────────────────┐                               │
│         │                         │                               │
│       FSR402                      ├──→ GPIO1 (ADC1_CH0)           │
│    (Pressure Sensor)              │                               │
│         │                         │    Input Range: 0-3.3V        │
│         └────────┬────────────────┘    ADC Range: 0-4095         │
│                  │                                                │
│                [1kΩ Resistor]                                     │
│                  │                                                │
│                 GND                                               │
│                                                                     │
│  Optional Filtering:                                              │
│  GPIO1 ──[100nF]──→ GND                                          │
│                                                                     │
│  Voltage Division Formula:                                        │
│  V_GPIO1 = 3.3V × R_fixed / (R_FSR + R_fixed)                   │
│  = 3.3V × 1k / (R_FSR + 1k)                                     │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Power Supply Design

### Power Budget Analysis

```
Component               Current (mA)    Notes
─────────────────────────────────────────────────────
ESP32-S3 (Idle)         80-100         With WiFi module
MAX30102                10             Typical operation
MAX30205                0.2            Low-power operation
MPU6050                 3.5            Normal mode
FSR402                  ~1             Static resistance
─────────────────────────────────────────────────────
Total Peak Current      ~120-150       mA

Operating Voltage       3.3V           Regulated
Supply Current from USB 5V, 1A minimum
```

### Power Supply Circuit

```
USB Port (5V, 1A)
    │
    ├─ [TVS Diode] ────┐
                       │
                   [AMS1117-3.3]
                       │
                   3V3 Output ──── To ESP32 & Sensors
                       │
                    [10µF Cap]
                       │
                      GND

Voltage Regulator Specifications (AMS1117-3.3):
• Input: 4.5-7V
• Output: Fixed 3.3V
• Maximum Current: 1A
• Dropout Voltage: ~1.3V @ 1A
• Output Ripple: < 80mV

Optional Power Supply Alternatives:
1. Integrated USB Power (ESP32-S3 has built-in USB)
2. 3.7V LiPo Battery with charge controller
3. External 3.3V power supply (lab PSU)
```

### Battery Operation (Optional)

```
For portable operation with LiPo Battery:

LiPo 3.7V Battery (1000-2000 mAh)
    │
    ├─ [TP4056 Charger] ──→ USB Port (charging)
    │
    └─ [AMS1117-3.3] ────→ Regulated 3.3V
        (Optional, if battery voltage > 3.6V)

Runtime Calculation:
• Battery Capacity: 1000 mAh
• Average Current: 100 mA
• Runtime: 1000 mAh / 100 mA = 10 hours

• Battery Capacity: 2000 mAh
• Average Current: 100 mA
• Runtime: 2000 mAh / 100 mA = 20 hours
```

---

## I2C Bus Configuration

### I2C Protocol Overview

```
I2C Bus Characteristics:
• Clock Speed: 100 kHz (Standard), 400 kHz (Fast)
• Voltage: 3.3V logic levels
• Bus Type: Open-drain with pull-up resistors
• Maximum Slave Devices: 127 per bus
• Cable Length: Up to 30 feet @ 100 kHz

ESP32-S3 I2C Configuration:
Wire.begin(SDA_PIN, SCL_PIN);  // GPIO8 (SDA), GPIO9 (SCL)
Wire.setClock(100000);          // 100 kHz (or 400000)
```

### Device Addressing

```
I2C Address Assignments on Smart Heart Monitor Bus:

Device          I2C Address    Binary      Configurable
────────────────────────────────────────────────────────
MAX30102        0x57           1010111     No (fixed)
MAX30205        0x48           1001000     Yes (A0-A2 pins)
MPU6050         0x68           1101000     Yes (AD0 pin)

Current Configuration:
MAX30102:       0x57 (default, tied to internal)
MAX30205:       0x48 (A0=L, A1=L, A2=L)
MPU6050:        0x68 (AD0=L, so 0x68; if AD0=H, then 0x69)
```

### Pull-up Resistor Calculation

```
Pull-up Resistor Selection (4.7kΩ typical):

For 100 kHz operation:
• Minimum pull-up: R_min = (V_CC - V_OL) / I_ol
  = (3.3 - 0.4) / 3.0 mA
  = 0.97 kΩ (very low)

• Maximum pull-up: R_max = 0.47 / (C_bus × f_clock)
  = 0.47 / (400 pF × 100 kHz)
  = ~11.75 kΩ

• Recommended: 4.7 kΩ (good compromise between speed and power)

Capacitive Load Estimation:
• ESP32 SDA/SCL pins: ~50 pF
• Sensor pull-down capacitance: ~50-100 pF per device
• PCB trace capacitance: ~50 pF
• Total: ~200-300 pF

Rise Time with 4.7k, 300pF:
τ (RC) = 4.7kΩ × 300pF = 1.41 µs
T_rise = 2.2 × τ ≈ 3.1 µs
T_rise_max @ 100kHz ≈ 1000 ns ✓ (within spec)
```

### I2C Bus Diagnostic Procedure

```cpp
// I2C Scanner - Detect all devices on bus
void i2cScan() {
    byte error, address;
    int nDevices = 0;
    
    Serial.println("Scanning I2C bus...");
    
    for(address = 1; address < 127; address++) {
        Wire.beginTransmission(address);
        error = Wire.endTransmission();
        
        if (error == 0) {
            Serial.print("I2C device found at address 0x");
            if (address < 16) Serial.print("0");
            Serial.println(address, HEX);
            nDevices++;
        }
    }
    
    if (nDevices == 0)
        Serial.println("No I2C devices found");
    else
        Serial.println("Scan complete");
}

// Expected Output (all devices present):
// I2C device found at address 0x48 (MAX30205)
// I2C device found at address 0x57 (MAX30102)
// I2C device found at address 0x68 (MPU6050)
// Scan complete
```

---

## Calibration Procedures

### 1. MAX30102 Calibration (Heart Rate & SpO2)

```
Calibration Steps:

1. Hardware Warmup:
   • Power on device, wait 5-10 seconds
   • Ensure proper sensor-to-skin contact
   • Allow IR/RED LEDs to stabilize

2. Finger Placement:
   • Place finger over sensor window
   • Ensure good light blocking
   • Maintain steady pressure (no movement)

3. Reference Values:
   • Heart Rate: Use medical pulse oximeter as reference
   • SpO2: Use calibrated pulse oximeter (±2% accuracy)
   • Collect 10 samples, calculate average error

4. Firmware Adjustment (if needed):
   • Modify LED current in setup:
     particleSensor.setPulseAmplitudeRed(40);    // 0-255
     particleSensor.setPulseAmplitudeIR(40);     // 0-255
   • Adjust sample rate:
     particleSensor.setSampleRate(400);          // samples/sec
   • Increase averaging:
     particleSensor.setSampleAveragingCount(8);  // 1,2,4,8,16...

5. Algorithm Tuning:
   • SpO2 calculation uses ratio-of-ratios
   • Formula: SpO2 = 110 - 25 × (R_ratio)
   • Adjust multiplier if needed
```

### 2. MAX30205 Calibration (Temperature)

```
Calibration Steps:

1. Reference Source:
   • Use calibrated thermometer (±0.1°C accuracy)
   • Ice bath (0°C) - for low-end calibration
   • Human body temperature (36.5-37.5°C)
   • Hot water (≤60°C) - for high-end calibration

2. Measurement Procedure:
   a) Place MAX30205 and reference thermometer together
   b) Wait 2-3 minutes for thermal stabilization
   c) Record both readings (sensor and reference)
   d) Repeat at 3-5 different temperatures

3. Calibration Data Collection:
   Temperature Point    Sensor Reading    Reference Reading    Error
   ──────────────────────────────────────────────────────────────────
   Ice Bath (0°C)       T_sensor          0.0°C               Error1
   Room Temp (25°C)     T_sensor          25.0°C              Error2
   Body Temp (37°C)     T_sensor          37.0°C              Error3
   Hot Water (50°C)     T_sensor          50.0°C              Error4

4. Error Analysis:
   • If error < ±0.5°C: No calibration needed
   • If systematic offset: Apply in firmware:
       float calibrated_temp = raw_temp + offset;
   • If non-linear: Use 2-point calibration
       calibrated = (T_measured - T_ref1) × 
                    (T_actual2 - T_actual1) / 
                    (T_ref2 - T_ref1) + T_actual1

5. Firmware Implementation:
   float tempC = (raw * 0.0625f) + 0.3; // +0.3°C offset example
```

### 3. MPU6050 Calibration (Accelerometer)

```
Accelerometer Offset Calibration:

1. Place Device Stationary:
   • Mount on level surface
   • Ensure no vibration
   • Wait 30 seconds for settling

2. Collect Offset Data:
   • Read 100 samples
   • Average each axis
   • Compute offset = (measured_average - 0)

3. Offset Storage (in firmware):
   int16_t ax_offset = -500;  // Example: ~0.03g offset
   int16_t ay_offset = 200;
   int16_t az_offset = -100;

4. Corrected Measurement:
   ax_corrected = (ax_raw - ax_offset) / 16384.0;
   ay_corrected = (ay_raw - ay_offset) / 16384.0;
   az_corrected = (az_raw - az_offset) / 16384.0;

5. Verification:
   • When stationary: magnitude ≈ 1.0g ✓
   • XY plane level: az ≈ ±1.0g ✓
   • Activity changes smoothly ✓

Typical Offset Values (±2g range, per 100 samples):
   Axis          Typical Offset       Notes
   ──────────────────────────────────────────
   X             ±500 LSB (±0.03g)    ±50 mV worst case
   Y             ±500 LSB (±0.03g)    Per datasheet
   Z             ±500 LSB (±0.03g)    Can be larger on Z
```

### 4. FSR402 Calibration (Pressure)

```
FSR402 Force Calibration:

1. Voltage Measurement Setup:
   • Remove FSR from circuit
   • Measure resistance with multimeter at various forces
   • Build lookup table

2. Force-to-Resistance Data Points:

   Applied Force    Measured Resistance    Expected Pressure (0-100)
   ──────────────────────────────────────────────────────────────────
   No force         > 1 MΩ                0%
   Light touch      200-500 kΩ            5-15%
   Moderate press   20-50 kΩ              40-70%
   Heavy press      5-10 kΩ               75-90%
   Maximum force    1-2 kΩ                95-100%

3. Voltage Divider Characterization:
   
   Assembled Circuit with 1kΩ fixed resistor:
   
   Force Applied       Measured ADC       Expected Pressure
   ────────────────────────────────────────────────────────
   0g                  0-50               0-1%
   ~0.5kg              500-800            12-20%
   ~1kg                1500-2000          37-49%
   ~2kg                2000-2500          49-61%
   ~5kg                3000-3500          73-85%
   ~10kg               3800-4095          93-100%

4. Non-Linear Correction (if needed):
   // FSR response is logarithmic, not linear
   // Use lookup table or polynomial fit
   
   float conductance = 1.0 / fsr_resistance;
   float force_estimate = pow(10.0, (log10(conductance) + 5.8) / 0.81);
   float pressure_score = force_estimate / 10.0 * 100.0;

5. Calibration in Firmware:
   float readFSR402_Calibrated() {
       int adcValue = analogRead(FSR_ADC_PIN);
       // Simple linear mapping (0-4095) → (0-100)
       float score = (adcValue / 4095.0f) * 100.0f;
       return constrain(score, 0.0f, 100.0f);
   }
```

---

## Assembly Instructions

### Pre-Assembly Checklist

```
☐ Gather all components from BOM
☐ Inspect PCB/breadboard for damage
☐ Verify all sensor modules are functional
☐ Check for solder bridges or cold joints (if PCB-based)
☐ Verify component orientation markers match schematics
☐ Test continuity on power and ground lines
```

### Step-by-Step Assembly

#### Phase 1: Power Supply & Decoupling

```
1. Power Bus Setup (on breadboard):
   ☐ Connect ESP32-S3 5V pin to positive rail
   ☐ Connect ESP32-S3 GND to negative rail
   ☐ Run 3.3V regulated supply to separate positive rail
   ☐ Share GND between all supplies

2. Decoupling Capacitors:
   ☐ Place 10µF capacitor near 3.3V regulator output
   ☐ Place 100nF capacitor at ESP32-S3 3V3 pin
   ☐ Keep leads short (< 1 cm)
   ☐ Connect both capacitors' GND to ground rail

3. Test Power:
   ☐ Apply 5V USB power
   ☐ Measure 3.3V output with multimeter
   ☐ Check for correct voltage (3.25-3.35V)
```

#### Phase 2: I2C Bus Assembly

```
1. Pull-up Resistors (4.7kΩ):
   ☐ Connect 4.7kΩ resistor from 3.3V to GPIO8 (SDA)
   ☐ Connect 4.7kΩ resistor from 3.3V to GPIO9 (SCL)
   ☐ Keep resistor leads short

2. I2C Bus Wiring:
   ☐ Connect GPIO8 → ALL SDA pins (MAX30102, MAX30205, MPU6050)
   ☐ Connect GPIO9 → ALL SCL pins (MAX30102, MAX30205, MPU6050)
   ☐ Use consistent wire colors (e.g., White=SDA, Black=SCL)

3. I2C Ground Reference:
   ☐ Connect all GND pins to common ground rail
   ☐ Ensure no floating GND connections
```

#### Phase 3: Individual Sensor Assembly

```
MAX30102 Assembly:
  1. ☐ Connect GND → Ground rail
  2. ☐ Connect SDA → GPIO8 (via I2C bus)
  3. ☐ Connect SCL → GPIO9 (via I2C bus)
  4. ☐ Connect VCC → 3.3V rail
  5. ☐ Add 100nF decoupling capacitor (VCC-GND)
  6. ☐ Verify LED window is clean and unobstructed
  
MAX30205 Assembly:
  1. ☐ Connect GND → Ground rail
  2. ☐ Connect SDA → GPIO8 (via I2C bus)
  3. ☐ Connect SCL → GPIO9 (via I2C bus)
  4. ☐ Connect V+ → 3.3V rail
  5. ☐ Connect A0, A1, A2 → GND (sets address to 0x48)
  6. ☐ Add 100nF decoupling capacitor (V+-GND)

MPU6050 Assembly:
  1. ☐ Connect GND → Ground rail
  2. ☐ Connect SDA → GPIO8 (via I2C bus)
  3. ☐ Connect SCL → GPIO9 (via I2C bus)
  4. ☐ Connect VCC → 3.3V rail
  5. ☐ Connect AD0 → GND (sets address to 0x68)
  6. ☐ Add 100nF decoupling capacitor (VCC-GND)

FSR402 Assembly:
  1. ☐ Connect one terminal to 3.3V via breadboard hole
  2. ☐ Connect other terminal to 1kΩ resistor
  3. ☐ Connect 1kΩ resistor to GND
  4. ☐ Connect junction (between FSR & 1k) to GPIO1
  5. ☐ Optional: Add 100nF capacitor from GPIO1 to GND
```

#### Phase 4: Final Connections & Testing

```
1. Double-check all connections:
   ☐ All power lines secure
   ☐ All ground lines secure
   ☐ No loose wires
   ☐ No exposed solder bridges

2. Power-on test:
   ☐ Connect USB power to ESP32-S3
   ☐ Observe power LED on ESP32-S3
   ☐ No smoke or unusual heat

3. Serial communication test:
   ☐ Upload I2C scanner sketch (see I2C section)
   ☐ Open serial monitor @ 115200 baud
   ☐ Verify detection of all 3 I2C devices:
      - 0x48 (MAX30205)
      - 0x57 (MAX30102)
      - 0x68 (MPU6050)

4. Sensor data verification:
   ☐ Load main firmware (main.cpp)
   ☐ Open serial monitor
   ☐ Verify sensor readings output:
      [DATA] HR=72.5  SpO2=97.2  Temp=36.4  Activity=0.02  Pressure=5.3
   ☐ Values should be within expected ranges
```

---

## Testing & Verification

### Hardware Validation Checklist

```
┌─ Power Supply ─────────────────────────────────────────┐
│ ☐ 5V USB supply measured with multimeter              │
│ ☐ 3.3V regulated output within specification          │
│ ☐ Current draw at idle < 150 mA                       │
│ ☐ No voltage sag under load (WiFi transmission)       │
└────────────────────────────────────────────────────────┘

┌─ I2C Bus ──────────────────────────────────────────────┐
│ ☐ Pull-up voltages measured at GPIO8/GPIO9 when idle  │
│ ☐ I2C scanner detects all 3 devices                   │
│ ☐ I2C frequency verified with oscilloscope (opt.)     │
│ ☐ No bus contention or lockup                         │
└────────────────────────────────────────────────────────┘

┌─ MAX30102 ─────────────────────────────────────────────┐
│ ☐ I2C address 0x57 responds                           │
│ ☐ LED indicators visible (optional)                   │
│ ☐ Heart rate reading within 50-130 bpm range         │
│ ☐ SpO2 reading within 80-100% range                  │
│ ☐ Data updates every 5 seconds                        │
└────────────────────────────────────────────────────────┘

┌─ MAX30205 ─────────────────────────────────────────────┐
│ ☐ I2C address 0x48 responds                           │
│ ☐ Temperature reading within -40 to +125°C range     │
│ ☐ Accuracy ±0.5°C verified with reference            │
│ ☐ Data updates every 5 seconds                        │
│ ☐ Resolution 0.0625°C (12-bit) confirmed             │
└────────────────────────────────────────────────────────┘

┌─ MPU6050 ──────────────────────────────────────────────┐
│ ☐ I2C address 0x68 responds                           │
│ ☐ Accelerometer readings vary with movement          │
│ ☐ Activity level range 0.0-1.0 confirmed             │
│ ☐ Stationary magnitude ≈ 1.0g                        │
│ ☐ No excessive drift or noise                         │
└────────────────────────────────────────────────────────┘

┌─ FSR402 ───────────────────────────────────────────────┐
│ ☐ ADC pin reads 0 when no force applied               │
│ ☐ ADC pin increases with applied force                │
│ ☐ Maximum reading > 3000 @ full force                 │
│ ☐ Pressure score 0-100 mapping verified              │
│ ☐ Response time < 100 ms                              │
└────────────────────────────────────────────────────────┘

┌─ WiFi & HTTP ──────────────────────────────────────────┐
│ ☐ ESP32-S3 connects to WiFi SSID                      │
│ ☐ Serial monitor shows local IP address              │
│ ☐ HTTP POST to Flask API succeeds (200/201 response) │
│ ☐ API server receives complete JSON payload           │
│ ☐ Response time < 500 ms                              │
└────────────────────────────────────────────────────────┘
```

### Functional Testing Script

```cpp
// Complete sensor verification sketch
#include <Arduino.h>
#include <Wire.h>

void setup() {
    Serial.begin(115200);
    delay(1000);
    
    Serial.println("=== Hardware Verification Test ===\n");
    
    Wire.begin(8, 9);  // SDA=8, SCL=9
    testPowerSupply();
    testI2CBus();
    testMAX30102();
    testMAX30205();
    testMPU6050();
    testFSR402();
}

void loop() {
    delay(1000);
}

void testPowerSupply() {
    Serial.println("1. Power Supply Test");
    int adc_3v3 = analogRead(A0);  // if pin connected to 3.3V via divider
    float voltage = (adc_3v3 / 4095.0) * 3.3 * (4.7 + 1.0) / 1.0; // if scaled
    Serial.printf("   3.3V Supply: %.2fV (Expected: 3.25-3.35V)\n", voltage);
    Serial.println();
}

void testI2CBus() {
    Serial.println("2. I2C Bus Scan");
    byte error, address;
    int nDevices = 0;
    
    for(address = 1; address < 127; address++) {
        Wire.beginTransmission(address);
        error = Wire.endTransmission();
        
        if (error == 0) {
            Serial.printf("   Found device @ 0x%02X\n", address);
            nDevices++;
        }
    }
    Serial.printf("   Total devices: %d (Expected: 3)\n", nDevices);
    Serial.println();
}

void testMAX30102() {
    Serial.println("3. MAX30102 Test (0x57)");
    Wire.beginTransmission(0x57);
    Wire.write(0x0A);  // FIFO read pointer
    Wire.endTransmission(false);
    if (Wire.requestFrom(0x57, 1) > 0) {
        Serial.println("   ✓ MAX30102 responds");
    } else {
        Serial.println("   ✗ MAX30102 not responding");
    }
    Serial.println();
}

void testMAX30205() {
    Serial.println("4. MAX30205 Test (0x48)");
    Wire.beginTransmission(0x48);
    Wire.write(0x00);  // Temperature register
    if (Wire.endTransmission(false) == 0) {
        if (Wire.requestFrom(0x48, 2) >= 2) {
            int16_t raw = (Wire.read() << 8) | Wire.read();
            float temp = raw * 0.0625f;
            Serial.printf("   Temperature: %.2f°C\n", temp);
        }
    } else {
        Serial.println("   ✗ MAX30205 not responding");
    }
    Serial.println();
}

void testMPU6050() {
    Serial.println("5. MPU6050 Test (0x68)");
    Wire.beginTransmission(0x68);
    Wire.write(0x6B);
    Wire.write(0x00);  // Wake up
    Wire.endTransmission();
    delay(10);
    
    Wire.beginTransmission(0x68);
    Wire.write(0x3B);
    Wire.endTransmission(false);
    if (Wire.requestFrom(0x68, 6) >= 6) {
        int16_t ax = (Wire.read() << 8) | Wire.read();
        int16_t ay = (Wire.read() << 8) | Wire.read();
        int16_t az = (Wire.read() << 8) | Wire.read();
        
        float ax_g = ax / 16384.0f;
        float ay_g = ay / 16384.0f;
        float az_g = az / 16384.0f;
        float mag = sqrt(ax_g*ax_g + ay_g*ay_g + az_g*az_g);
        
        Serial.printf("   Accel: X=%.2fg Y=%.2fg Z=%.2fg Mag=%.2fg\n", 
                      ax_g, ay_g, az_g, mag);
    } else {
        Serial.println("   ✗ MPU6050 not responding");
    }
    Serial.println();
}

void testFSR402() {
    Serial.println("6. FSR402 Test (GPIO1)");
    int adcValue = analogRead(1);
    float pressure = (adcValue / 4095.0f) * 100.0f;
    Serial.printf("   ADC Value: %d (0-4095)\n", adcValue);
    Serial.printf("   Pressure Score: %.1f%% (0-100%%)\n", pressure);
    Serial.println();
}
```

---

## Troubleshooting Guide

### Common Issues & Solutions

#### Issue 1: ESP32-S3 Not Detecting Any I2C Devices

```
Symptoms:
  • I2C scanner returns "No devices found"
  • All I2C transactions return error
  • Serial output shows repeated scan attempts

Diagnosis Steps:
  1. Visual Inspection:
     ☐ Check GPIO8/GPIO9 wiring (not swapped)
     ☐ Verify all GND connections
     ☐ Check for loose wires or cold solder joints
  
  2. Voltage Measurement:
     ☐ Measure 3.3V on power rail (should be 3.25-3.35V)
     ☐ Measure pull-up resistor voltage:
        - GPIO8 should idle near 3.3V
        - GPIO9 should idle near 3.3V
     ☐ If voltages low, check pull-up resistor value

  3. Wire.begin() Configuration:
     ☐ Verify correct pins: Wire.begin(8, 9);
     ☐ Check if internal pull-ups are sufficient:
        Wire.setPullupMode(WIRE_PULLUP_DEFAULT);

Solutions:
  • Add external 4.7kΩ pull-up resistors
  • Check for shorted SDA/SCL lines
  • Reduce I2C clock speed temporarily:
    Wire.setClock(50000);  // 50 kHz for debugging
  • Replace I2C cables with shielded wires
  • Test each sensor individually on separate breadboard
```

#### Issue 2: Intermittent I2C Bus Lockup

```
Symptoms:
  • I2C scanner works sometimes, fails other times
  • Sensors respond but then freeze
  • System requires power reset to recover
  
Causes:
  • Noise on I2C bus (cross-talk)
  • Capacitive coupling from WiFi transmissions
  • Sensor firmware bugs or crashes
  • Insufficient pull-up resistance

Solutions:
  1. Add Series Resistors (EMI filtering):
     3.3V ──[4.7k]──┬─[100Ω]──→ GPIO8 (SDA)
                     │
     3.3V ──[4.7k]──┬─[100Ω]──→ GPIO9 (SCL)
  
  2. Improve Grounding:
     • Add ground plane in PCB
     • Use star grounding topology
     • Minimize ground loop area

  3. Electrical Shielding:
     • Use shielded I2C cables
     • Route away from WiFi antenna
     • Add ferrite clamps to wires

  4. Add I2C Bus Buffer/Repeater:
     • NXP P82B715 I2C extender
     • Isolates loads on I2C bus
```

#### Issue 3: MAX30102 Not Detecting Heart Rate

```
Symptoms:
  • HR = 0 bpm or unrealistic values
  • SpO2 = 0% or always 100%
  • Sensor responds to I2C but no real data

Causes:
  • Poor optical contact with skin
  • Finger movement during measurement
  • LED current insufficient
  • Sensor saturation (too bright ambient light)

Solutions:
  1. Placement & Contact:
     ☐ Place sensor window flat on fingertip
     ☐ Ensure uniform light blocking
     ☐ Avoid sensor movement during sampling
     ☐ Use adhesive bandage to hold in place

  2. LED Current Adjustment:
     particleSensor.setPulseAmplitudeRed(50);    // 0-255
     particleSensor.setPulseAmplitudeIR(50);
     
     Try values: 25, 40, 60, 100 to find optimal
  
  3. Sampling Optimization:
     particleSensor.setSampleRate(400);          // Hz
     particleSensor.setSampleAveragingCount(8);  // Samples
  
  4. Ambient Light Rejection:
     • Reduce ambient light exposure
     • Use lens extension or cover
     • Apply black tape around sensor
```

#### Issue 4: MAX30205 Temperature Readings Incorrect

```
Symptoms:
  • Temperature reads 0°C or -40°C
  • Values don't match reference thermometer
  • Temperature stuck or not updating

Diagnosis:
  Serial.println("[MAX30205] Raw Register Values:");
  Wire.beginTransmission(0x48);
  Wire.write(0x00);
  Wire.endTransmission(false);
  int16_t raw = (Wire.read() << 8) | Wire.read();
  Serial.printf("Raw value: 0x%04X\n", raw);
  
  Expected range: 0x0000 (-40°C) to 0x1F80 (+125°C)

Solutions:
  1. Check I2C Communication:
     ☐ Verify address 0x48 detected in I2C scan
     ☐ Check read/write timing (> 100ms conversion)
  
  2. Thermal Contact:
     ☐ Ensure sensor pressed against object
     ☐ Allow 10+ seconds for thermal equilibrium
     ☐ Avoid air gaps
  
  3. Address Verification:
     ☐ All A0, A1, A2 pins connected to GND
     ☐ Expected address: 0x48
     ☐ If using different address, update code
  
  4. Calibration (if systematic offset):
     tempC = (raw * 0.0625f) + 0.5;  // Add offset
```

#### Issue 5: MPU6050 Activity Level Not Working

```
Symptoms:
  • Activity always 0.0
  • Activity always near 1.0
  • No change with movement

Causes:
  • Sensor not waking up (power down mode)
  • Accelerometer range misconfigured
  • Offset calibration drift

Solutions:
  1. Wake Sensor:
     Wire.beginTransmission(0x68);
     Wire.write(0x6B);
     Wire.write(0x00);  // Clear sleep bit
     Wire.endTransmission();
     delay(10);

  2. Verify FS_SEL (range setting):
     Wire.beginTransmission(0x68);
     Wire.write(0x1C);  // ACCEL_CONFIG
     Wire.write(0x00);  // ±2g range (16384 LSB/g)
     Wire.endTransmission();

  3. Offset Calibration:
     Collect 100 stationary readings
     Calculate mean offset for each axis
     Subtract from all future readings

  4. Test Manually:
     Serial.printf("Accel: X=%.2fg Y=%.2fg Z=%.2fg\n", ax_g, ay_g, az_g);
     // Shake device, observe changes
```

#### Issue 6: FSR402 Pressure Always 0 or Always 100

```
Symptoms:
  • ADC reads 0 or 4095 consistently
  • No change with applied force
  • Pressure score saturated

Causes:
  • FSR not properly installed
  • Wrong GPIO pin or ADC channel
  • Voltage divider miscalculation

Solutions:
  1. Verify Pin Connection:
     ☐ Check GPIO1 is correct ADC pin
     ☐ Measure ADC voltage with multimeter
     ☐ Should vary from ~0V (no force) to ~1.65V (max)

  2. Test ADC Reading:
     void setup() {
         Serial.begin(115200);
         pinMode(1, INPUT);
     }
     
     void loop() {
         int adc = analogRead(1);
         Serial.printf("ADC: %d\n", adc);
         delay(100);
     }
     
     Expected: 0→4095 as force increases

  3. Voltage Divider Check:
     Without force:
       V_ADC = 3.3V × 1k / (R_FSR + 1k) ≈ 0V
     With max force:
       V_ADC = 3.3V × 1k / (1k + 1k) = 1.65V

  4. Recalibrate Scaling:
     float score = (adcValue / 4095.0f) * 100.0f;
     // If reading tops out at 3000:
     // float score = (adcValue / 3000.0f) * 100.0f;
```

#### Issue 7: WiFi Connection Failing

```
Symptoms:
  • "WiFi FAILED to connect" message
  • Continuous connection attempts
  • API requests timeout

Solutions:
  1. Verify WiFi Credentials:
     const char* WIFI_SSID = "YOUR_SSID";           // Exact case
     const char* WIFI_PASSWORD = "YOUR_PASSWORD";   // Exact password

  2. Check WiFi Network:
     ☐ Ensure 2.4 GHz network available
     ☐ ESP32-S3 does NOT support 5 GHz
     ☐ Check network availability with phone
     ☐ Verify signal strength (RSSI > -80 dBm)

  3. Improve Connection:
     WiFi.mode(WIFI_STA);
     WiFi.setAutoReconnect(true);
     WiFi.persistent(true);

  4. Check API URL:
     const char* API_URL = "http://192.168.1.100:5000/sensor_data";
     ☐ Replace IP with actual host computer IP
     ☐ Verify Flask server is running
     ☐ Test URL in browser first

  5. Network Isolation (if needed):
     • Create separate 2.4 GHz SSID for IoT
     • Disable WiFi security temporarily for testing
     • Move ESP32-S3 closer to router
```

---

## Specifications Summary Table

```
╔═════════════════════════════════════════════════════════════════════╗
║             Smart Heart Monitor Hardware Specifications             ║
╚═════════════════════════════════════════════════════════════════════╝

POWER SUPPLY
────────────────────────────────────────────────────────────
Input Voltage:              5V USB, or 3.7V LiPo
Operating Current:          100-150 mA peak
Regulated Output:           3.3V, 1A capacity
Quiescent Current:          ~80 mA (ESP32-S3 WiFi on)

I2C BUS
────────────────────────────────────────────────────────────
Data Lines (SDA/SCL):       GPIO8 / GPIO9
Clock Speed:                100 kHz (standard mode)
Max Devices:                3 (as configured)
Pull-up Resistors:          4.7 kΩ (external)
Bus Voltage:                3.3V

HEART RATE SENSOR (MAX30102)
────────────────────────────────────────────────────────────
I2C Address:                0x57
Measurement Range:          30-254 bpm
Accuracy:                   ±1-2 bpm
SpO2 Range:                 0-100%
Response Time:              < 1 second
Update Rate:                Up to 400 Hz (configurable)

TEMPERATURE SENSOR (MAX30205)
────────────────────────────────────────────────────────────
I2C Address:                0x48
Measurement Range:          -40 to +125°C
Accuracy:                   ±0.5°C (0-50°C)
Resolution:                 0.0625°C (12-bit)
Response Time:              100 ms conversion
Update Rate:                Every 100-250 ms

ACCELEROMETER (MPU6050)
────────────────────────────────────────────────────────────
I2C Address:                0x68
Axes:                       3 (X, Y, Z)
Range:                      ±2g (16384 LSB/g)
Resolution:                 16-bit
Bandwidth:                   ~44 Hz
Activity Sensitivity:        Motion detection ~0.1g

PRESSURE SENSOR (FSR402)
────────────────────────────────────────────────────────────
ADC Pin:                    GPIO1 (ADC1_CH0)
Force Range:                0-10+ kg
Resolution:                 12-bit ADC (0-4095)
Response Time:              < 3 ms
Output Range:               0-100% pressure score
Voltage Divider:            1kΩ fixed, FSR variable

TIMING & UPDATES
────────────────────────────────────────────────────────────
Sensor Read Interval:       5 seconds
API POST Interval:          5 seconds
HTTP Response Time:         < 500 ms
Dashboard Refresh:          5 seconds (5000 ms)

TYPICAL SENSOR READINGS
────────────────────────────────────────────────────────────
Heart Rate (Resting):       60-100 bpm
Heart Rate (Exercise):      120-180 bpm
SpO2 (Healthy):             95-100%
SpO2 (Low oxygen):          < 95%
Temperature (Normal):       36.5-37.5°C
Activity Level (Rest):      0.0-0.2
Activity Level (Exercise):  0.5-1.0
Pressure Score (No touch):  0-5%
Pressure Score (Pressed):   20-100%
```

---

## Component Sourcing

### Recommended Suppliers

```
Component                   Supplier                Part Number    Cost
─────────────────────────────────────────────────────────────────────
ESP32-S3 DevKit-C-1         Mouser, DigiKey         ESP32-S3-DEVK   $12-15
MAX30102 Breakout           SparkFun                SEN-15219       $40-50
MAX30205 IC                 Mouser, DigiKey         MAX30205MTA+    $3-5
MPU6050 Breakout            Amazon, AliExpress      MPU6050-BOARD   $2-4
FSR402 Sensor               SparkFun, Adafruit      SEN-09375       $4-6
Pull-up Resistors           Local electronics       4.7kΩ           $0.10
Decoupling Capacitors       Local electronics       100nF, 10µF     $0.10
Breadboard & Wires          Amazon                  400-hole board  $2-3
USB Cables & Connectors     Amazon                  Assorted        $2-5

Total Kit Cost: $45-95
```

---

## Conclusion

This comprehensive hardware implementation guide covers:
✓ Complete bill of materials and sourcing
✓ Detailed wiring diagrams and schematics
✓ Sensor specifications and I2C configuration
✓ Power supply design and calculations
✓ Step-by-step assembly instructions
✓ Testing, verification, and calibration procedures
✓ Extensive troubleshooting guide

For successful hardware implementation, follow the assembly steps carefully, verify each section before moving to the next, and test thoroughly using the provided diagnostic scripts.

For questions or additional support, refer to individual sensor datasheets or the project README.md file.

---

**Last Updated:** June 19, 2026
**Hardware Version:** 1.0 (ESP32-S3 + 4-Sensor Configuration)
**Document Version:** 1.0