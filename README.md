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
```

---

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