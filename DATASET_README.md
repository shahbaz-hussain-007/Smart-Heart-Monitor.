# 📊 Dataset Analysis & Recommendations

## Current Dataset Status

### Size & Composition
- **Total Entries:** 100 samples
- **File:** `smart-heart-monitor/dataset/Smart_Heart_Monitoring Dataset.csv`
- **Format:** CSV with 8 columns (before cleaning)

### Data Quality Issues Found

1. **Duplicate Column Name**
   - Column "Status" appears twice in the raw CSV
   - Pandas automatically renames to "Status" and "Status.1"
   - The target variable is stored in "Status.1"

2. **Unnecessary Columns**
   - `Pressure_Level` — redundant (derived from Pressure_Score)
   - `Status` (string version) — replaced by numeric Status.1
   - These are automatically removed during preprocessing

3. **Features Retained**
   - `HeartRate` — beats per minute
   - `SpO2` — blood oxygen saturation (%)
   - `Temperature` — body temperature (°C)
   - `EDA_Moisture` — electrodermal activity
   - `Pressure_Score` — pressure measurement (0-100)
   - `Status.1` — target class (0=Normal, 1=Warning, 2=Critical)

---

## Is 100 Entries Enough?

### Minimum Requirements
- **Bare minimum:** 100 samples is acceptable for 3-class classification
- **Better practice:** 200-500+ entries recommended for robust models
- **Your split:** 80 training / 20 testing = only 80 training samples

### Risk Assessment

| Aspect | Status | Impact |
|--------|--------|--------|
| Sample Size | ⚠️ Limited | Higher risk of overfitting |
| Class Balance | ℹ️ Check needed | May bias predictions toward majority class |
| Generalization | ⚠️ Risky | Model may not perform well on unseen data |
| Cross-Validation | ✅ Mitigated | GridSearchCV with 5-fold CV helps |

---

## Data Fixes Applied

The `train.py` script automatically handles:

✅ Column cleanup — removes duplicates and unnecessary columns  
✅ Data type conversion — ensures numeric columns are properly typed  
✅ Missing value handling — fills with median if needed  
✅ Outlier capping — uses IQR method to handle extreme values  
✅ Feature scaling — StandardScaler for distance-based models  
✅ Train/test split — stratified 80/20 with random_state=42  

---

## Recommendations to Improve Model Quality

### 1. **Expand the Dataset** (Best Option)
- Collect more real sensor readings from ESP32 hardware
- Target: **300+ samples minimum** for production use
- Distribute evenly across all 3 classes (Normal, Warning, Critical)

### 2. **Data Augmentation** (If more data unavailable)
- Use synthetic data generation techniques
- SMOTE (Synthetic Minority Over-sampling) for imbalanced classes
- Gaussian noise addition to existing samples

```python
# Example with imbalanced-learn library
from imblearn.over_sampling import SMOTE
smote = SMOTE(random_state=42)
X_resampled, y_resampled = smote.fit_resample(X_train, y_train)
```

### 3. **Robust Model Selection**
- ✅ Already done: GridSearchCV with cross-validation
- Use ensemble methods (Random Forest, XGBoost, AdaBoost)
- Monitor for overfitting with validation curves

### 4. **Class Balance Check**
Run this to verify distribution:
```python
import pandas as pd
df = pd.read_csv("smart-heart-monitor/dataset/Smart_Heart_Monitoring Dataset.csv")
print(df.iloc[:, -1].value_counts())
```

Expected: Roughly equal split across 0, 1, 2 classes

---

## Running the Training Pipeline

### Prerequisites
```cmd
pip install flask requests joblib scikit-learn numpy pandas matplotlib seaborn
```

### Train the Model
```cmd
cd smart-heart-monitor
python train.py
```

### Output Files Generated
- `models/heart_monitor.pkl` — Trained Random Forest model
- `models/scaler.pkl` — Feature scaler for prediction
- `reports/evaluation_report.txt` — Full performance metrics
- `reports/plots/` — 7 visualization plots

---

## Model Performance Expectations

With **100 samples**, expect:
- **Accuracy:** 70-85% (reasonable for limited data)
- **Precision:** May vary by class
- **Recall:** Subject to class imbalance
- **F1 Score:** Best overall metric for imbalanced data

### With **300+ samples**, expect:
- **Accuracy:** 85-95%
- More stable cross-validation scores
- Better generalization to production data

---

## Next Steps

1. **Immediate:** Run `train.py` to generate baseline model
2. **Short-term:** Collect more sensor data (target 200 entries)
3. **Medium-term:** Implement data augmentation if collection slow
4. **Long-term:** Deploy ESP32 hardware to continuously update dataset

---

## File Structure

```
smart-heart-monitor/
├── dataset/
│   └── Smart_Heart_Monitoring Dataset.csv    (100 entries)
├── models/
│   ├── heart_monitor.pkl                     (trained model)
│   └── scaler.pkl                            (feature scaler)
├── reports/
│   ├── evaluation_report.txt                 (metrics)
│   └── plots/                                (7 visualizations)
├── train.py                                  (training pipeline)
├── predict.py                                (inference)
└── api.py                                    (Flask endpoints)
```

---

**Last Updated:** June 23, 2026  
**Dataset Version:** 1.0 (100 entries)  
**Recommendation:** Expand to 300+ entries for production deployment