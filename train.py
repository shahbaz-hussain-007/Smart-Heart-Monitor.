"""
===========================================================================
train.py -- Smart Heart Monitoring Phone Case
===========================================================================
Complete ML pipeline covering Phases 1-8:
  1. Data Inspection
  2. Exploratory Data Analysis (visualisations -> reports/plots/)
  3. Data Preprocessing
  4. Baseline Model (Random Forest)
  5. Model Comparison (RF, DT, KNN, LR, XGB)
  6. Hyperparameter Tuning (GridSearchCV on RF)
  7. Feature Importance
  8. Model Saving (joblib -> models/heart_monitor.pkl)
===========================================================================
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

# -- scikit-learn --
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression

# -- XGBoost (optional) --
try:
    from xgboost import XGBClassifier
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False

warnings.filterwarnings('ignore')
sns.set_style('whitegrid')
plt.rcParams['figure.dpi'] = 120

# -- Paths --
DATA_PATH       = "dataset/Smart_Heart_Monitoring Dataset.csv"
PLOTS_DIR       = "reports/plots"
MODELS_DIR      = "models"
REPORT_FILE     = "reports/evaluation_report.txt"

os.makedirs(PLOTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# =========================================================================
# PHASE 1 -- DATA INSPECTION
# =========================================================================
print("=" * 70)
print("PHASE 1 -- DATA INSPECTION")
print("=" * 70)

df = pd.read_csv(DATA_PATH)

# The dataset has duplicate column name 'Status' so pandas renames to
# 'Status' and 'Status.1'.  The spec says the target is 'Status.1'.
# We also have a 'Status' (string) column and a 'Pressure_Level' column
# that we will drop.  Keep only the 6 columns listed in the requirements.
COLUMNS_KEEP = ["HeartRate", "SpO2", "Temperature",
                "EDA_Moisture", "Pressure_Score", "Status.1"]

# Rename first Status column to avoid confusion, then select target columns
df.columns = ["HeartRate","SpO2","Temperature","EDA_Moisture",
              "Status_str","Pressure_Score","Pressure_Level","Status.1"]

df = df[COLUMNS_KEEP]
df["Status.1"] = df["Status.1"].astype(int)

print("\n--- df.head() ---")
print(df.head())

print("\n--- df.info() ---")
print(df.info())

print("\n--- df.describe() ---")
print(df.describe())

print(f"\n--- df.shape --- {df.shape}")

print("\n--- Missing values ---")
print(df.isnull().sum())

print("\n--- Duplicated rows ---")
print(f"Duplicated rows: {df.duplicated().sum()}")

# -- Report: missing / outliers / dtypes / class balance --
print("\n--- Data types ---")
print(df.dtypes)

print("\n--- Class distribution (Status.1) ---")
print(df["Status.1"].value_counts().sort_index())

# -- Quick outlier check via IQR --
print("\n--- Outlier summary (IQR method) ---")
numeric_cols = ["HeartRate","SpO2","Temperature","EDA_Moisture","Pressure_Score"]
for c in numeric_cols:
    Q1 = df[c].quantile(0.25)
    Q3 = df[c].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    outliers = df[(df[c] < lower) | (df[c] > upper)]
    print(f"  {c:20s}  lower={lower:6.2f}  upper={upper:6.2f}  "
          f"outliers={len(outliers):3d}  ({100*len(outliers)/len(df):.1f}%)")

# =========================================================================
# PHASE 2 -- EXPLORATORY DATA ANALYSIS
# =========================================================================
print("\n" + "=" * 70)
print("PHASE 2 -- EXPLORATORY DATA ANALYSIS")
print("=" * 70)

# -- 2a. Class Distribution --
fig, ax = plt.subplots(figsize=(6, 4))
sns.countplot(data=df, x="Status.1", palette="viridis", ax=ax)
ax.set_title("Class Distribution (Status.1)")
ax.set_xlabel("Class [0=Normal 1=Warning 2=Critical]")
ax.set_ylabel("Count")
for p in ax.patches:
    ax.annotate(f"{p.get_height()}", (p.get_x()+p.get_width()/2, p.get_height()),
                ha="center", va="bottom")
fig.tight_layout()
fig.savefig(os.path.join(PLOTS_DIR, "01_class_distribution.png"))
plt.close()
print("  [OK] 01_class_distribution.png")

# -- 2b. Histograms --
fig, axes = plt.subplots(2, 3, figsize=(14, 8))
axes = axes.flatten()
for idx, col in enumerate(numeric_cols):
    sns.histplot(data=df, x=col, hue="Status.1", kde=True, palette="viridis",
                 ax=axes[idx], bins=15)
    axes[idx].set_title(f"Histogram -- {col}")
axes[-1].axis("off")  # empty the last subplot
fig.tight_layout()
fig.savefig(os.path.join(PLOTS_DIR, "02_histograms.png"))
plt.close()
print("  [OK] 02_histograms.png")

# -- 2c. Boxplots --
fig, axes = plt.subplots(1, 5, figsize=(18, 5))
for idx, col in enumerate(numeric_cols):
    sns.boxplot(data=df, x="Status.1", y=col, palette="viridis", ax=axes[idx])
    axes[idx].set_title(f"Boxplot -- {col}")
fig.tight_layout()
fig.savefig(os.path.join(PLOTS_DIR, "03_boxplots.png"))
plt.close()
print("  [OK] 03_boxplots.png")

# -- 2d. Correlation Heatmap --
fig, ax = plt.subplots(figsize=(8, 6))
corr = df.corr(numeric_only=True)
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0,
            square=True, ax=ax)
ax.set_title("Correlation Heatmap")
fig.tight_layout()
fig.savefig(os.path.join(PLOTS_DIR, "04_correlation_heatmap.png"))
plt.close()
print("  [OK] 04_correlation_heatmap.png")

# -- 2e. Pairplots (dataset is only 100 rows -- fine to run) --
fig = sns.pairplot(data=df, vars=numeric_cols, hue="Status.1",
                   palette="viridis", diag_kind="kde")
fig.savefig(os.path.join(PLOTS_DIR, "05_pairplots.png"))
plt.close()
print("  [OK] 05_pairplots.png")

# =========================================================================
# PHASE 3 -- DATA PREPROCESSING
# =========================================================================
print("\n" + "=" * 70)
print("PHASE 3 -- DATA PREPROCESSING")
print("=" * 70)

X = df[numeric_cols].copy()
y = df["Status.1"].copy()

print(f"\n  X shape: {X.shape}")
print(f"  y shape: {y.shape}")
print(f"  y distribution:\n{y.value_counts().sort_index()}")

# -- Missing values --
print(f"\n  Missing values in X: {X.isnull().sum().sum()}")
if X.isnull().sum().sum() > 0:
    X = X.fillna(X.median())
    print("  -> Filled with median.")

# -- Outlier handling (capping via IQR) --
print("\n  Outlier handling: capping with IQR bounds")
for c in numeric_cols:
    Q1 = X[c].quantile(0.25)
    Q3 = X[c].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR
    before = ((X[c] < lower) | (X[c] > upper)).sum()
    X[c] = X[c].clip(lower, upper)
    after = ((X[c] < lower) | (X[c] > upper)).sum()
    if before > 0:
        print(f"    {c:20s}: capped {before} outlier(s)")

# -- Train/Test split --
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"\n  Train size: {X_train.shape[0]}  |  Test size: {X_test.shape[0]}")

# -- Scaling comparison --
#    For Random Forest scaling is NOT required because RF is tree-based
#    and only cares about splits, not distances.  However for KNN and
#    Logistic Regression scaling IS required.  We'll keep a scaler for
#    those models.
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled  = scaler.transform(X_test)

print("\n  -- Scaling note --")
print("  Scaling is NOT required for Random Forest / Decision Tree / XGBoost")
print("  because they are tree-based models (threshold splits are invariant")
print("  to monotonic transformations).  However scaling IS required for")
print("  KNN (distance-based) and Logistic Regression (gradient descent).")
print("  We keep both versions for the model comparison phase.")

# =========================================================================
# PHASE 4 -- BASELINE MODEL  (Random Forest)
# =========================================================================
print("\n" + "=" * 70)
print("PHASE 4 -- BASELINE MODEL (Random Forest)")
print("=" * 70)

rf_base = RandomForestClassifier(random_state=42)
rf_base.fit(X_train, y_train)
y_pred_base = rf_base.predict(X_test)

acc_base  = accuracy_score(y_test, y_pred_base)
prec_base = precision_score(y_test, y_pred_base, average="weighted")
rec_base  = recall_score(y_test, y_pred_base, average="weighted")
f1_base   = f1_score(y_test, y_pred_base, average="weighted")

print(f"\n  Accuracy:  {acc_base:.4f}")
print(f"  Precision: {prec_base:.4f}")
print(f"  Recall:    {rec_base:.4f}")
print(f"  F1 Score:  {f1_base:.4f}")

print("\n  Confusion Matrix:")
cm_base = confusion_matrix(y_test, y_pred_base)
print(cm_base)

# Plot confusion matrix
fig, ax = plt.subplots(figsize=(5, 4))
sns.heatmap(cm_base, annot=True, fmt="d", cmap="Blues", cbar=False,
            xticklabels=["Normal","Warning","Critical"],
            yticklabels=["Normal","Warning","Critical"], ax=ax)
ax.set_title("Confusion Matrix -- Random Forest (Baseline)")
ax.set_xlabel("Predicted")
ax.set_ylabel("Actual")
fig.tight_layout()
fig.savefig(os.path.join(PLOTS_DIR, "06_confusion_matrix_baseline.png"))
plt.close()
print("  [OK] 06_confusion_matrix_baseline.png")

print("\n  Classification Report:")
print(classification_report(y_test, y_pred_base,
                            target_names=["Normal","Warning","Critical"]))

# =========================================================================
# PHASE 5 -- MODEL COMPARISON
# =========================================================================
print("\n" + "=" * 70)
print("PHASE 5 -- MODEL COMPARISON")
print("=" * 70)

models = {
    "Random Forest":        RandomForestClassifier(random_state=42),
    "Decision Tree":        DecisionTreeClassifier(random_state=42),
    "KNN":                  KNeighborsClassifier(),
    "Logistic Regression":  LogisticRegression(random_state=42, max_iter=1000),
}
if XGB_AVAILABLE:
    models["XGBoost"] = XGBClassifier(random_state=42, eval_metric="mlogloss",
                                      verbosity=0)

# KNN & LR need scaled data; tree-based models use raw
results = []
for name, model in models.items():
    if name in ("KNN", "Logistic Regression"):
        model.fit(X_train_scaled, y_train)
        preds = model.predict(X_test_scaled)
    else:
        model.fit(X_train, y_train)
        preds = model.predict(X_test)

    acc  = accuracy_score(y_test, preds)
    prec = precision_score(y_test, preds, average="weighted")
    rec  = recall_score(y_test, preds, average="weighted")
    f1   = f1_score(y_test, preds, average="weighted")

    results.append({"Model": name, "Accuracy": acc,
                    "Precision": prec, "Recall": rec, "F1": f1})
    print(f"  {name:22s}  Acc={acc:.4f}  Prec={prec:.4f}  "
          f"Rec={rec:.4f}  F1={f1:.4f}")

results_df = pd.DataFrame(results).sort_values("F1", ascending=False)
print("\n  -- Comparison Table --")
print(results_df.to_string(index=False))

# -- Recommend best --
best_model_name = results_df.iloc[0]["Model"]
print(f"\n  >> Recommended model: {best_model_name} "
      f"(F1 = {results_df.iloc[0]['F1']:.4f})")

# =========================================================================
# PHASE 6 -- HYPERPARAMETER TUNING (Random Forest)
# =========================================================================
print("\n" + "=" * 70)
print("PHASE 6 -- HYPERPARAMETER TUNING (GridSearchCV on Random Forest)")
print("=" * 70)

param_grid = {
    "n_estimators":      [50, 100, 200],
    "max_depth":         [None, 10, 20],
    "min_samples_split": [2, 5, 10]
}

rf_tune = RandomForestClassifier(random_state=42)
grid = GridSearchCV(
    rf_tune, param_grid, cv=5,
    scoring="f1_weighted", n_jobs=-1, verbose=0
)
grid.fit(X_train, y_train)

print(f"\n  Best parameters: {grid.best_params_}")
print(f"  Best CV F1:      {grid.best_score_:.4f}")

best_rf = grid.best_estimator_
y_pred_tuned = best_rf.predict(X_test)

acc_tuned  = accuracy_score(y_test, y_pred_tuned)
prec_tuned = precision_score(y_test, y_pred_tuned, average="weighted")
rec_tuned  = recall_score(y_test, y_pred_tuned, average="weighted")
f1_tuned   = f1_score(y_test, y_pred_tuned, average="weighted")

print(f"\n  Tuned RF on test set:")
print(f"    Accuracy:  {acc_tuned:.4f}  (delta {acc_tuned-acc_base:+.4f})")
print(f"    Precision: {prec_tuned:.4f}  (delta {prec_tuned-prec_base:+.4f})")
print(f"    Recall:    {rec_tuned:.4f}  (delta {rec_tuned-rec_base:+.4f})")
print(f"    F1 Score:  {f1_tuned:.4f}  (delta {f1_tuned-f1_base:+.4f})")

# =========================================================================
# PHASE 7 -- FEATURE IMPORTANCE
# =========================================================================
print("\n" + "=" * 70)
print("PHASE 7 -- FEATURE IMPORTANCE")
print("=" * 70)

importances = best_rf.feature_importances_
feat_df = pd.DataFrame({
    "Feature": numeric_cols,
    "Importance": importances
}).sort_values("Importance", ascending=False)

print("\n  Ranked Feature Importance:")
print(feat_df.to_string(index=False))

# Bar chart
fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(data=feat_df, x="Importance", y="Feature", palette="viridis", ax=ax)
ax.set_title("Feature Importance -- Random Forest (Tuned)")
for i, v in enumerate(feat_df["Importance"]):
    ax.text(v + 0.005, i, f"{v:.3f}", va="center")
fig.tight_layout()
fig.savefig(os.path.join(PLOTS_DIR, "07_feature_importance.png"))
plt.close()
print("  [OK] 07_feature_importance.png")

# =========================================================================
# PHASE 8 -- MODEL SAVING
# =========================================================================
print("\n" + "=" * 70)
print("PHASE 8 -- MODEL SAVING")
print("=" * 70)

model_path = os.path.join(MODELS_DIR, "heart_monitor.pkl")
joblib.dump(best_rf, model_path)
print(f"  [OK] Model saved to {model_path}")

# Also save the scaler for KNN/LR if needed later
scaler_path = os.path.join(MODELS_DIR, "scaler.pkl")
joblib.dump(scaler, scaler_path)
print(f"  [OK] Scaler saved to {scaler_path}")

# =========================================================================
# GENERATE EVALUATION REPORT
# =========================================================================
print("\n" + "=" * 70)
print("GENERATING EVALUATION REPORT")
print("=" * 70)

with open(REPORT_FILE, "w") as f:
    f.write("=" * 70 + "\n")
    f.write("SMART HEART MONITORING -- ML MODEL EVALUATION REPORT\n")
    f.write("=" * 70 + "\n\n")

    f.write(f"Dataset shape: {df.shape}\n")
    f.write(f"Class distribution:\n{df['Status.1'].value_counts().sort_index().to_string()}\n\n")

    f.write("PHASE 1 -- DATA INSPECTION\n")
    f.write("-" * 40 + "\n")
    f.write(f"Missing values: {df.isnull().sum().sum()}\n")
    f.write(f"Duplicated rows: {df.duplicated().sum()}\n\n")

    f.write("PHASE 4 -- BASELINE (Random Forest)\n")
    f.write("-" * 40 + "\n")
    f.write(f"Accuracy : {acc_base:.4f}\n")
    f.write(f"Precision: {prec_base:.4f}\n")
    f.write(f"Recall   : {rec_base:.4f}\n")
    f.write(f"F1 Score : {f1_base:.4f}\n")
    f.write(f"Confusion Matrix:\n{cm_base}\n\n")

    f.write("PHASE 5 -- MODEL COMPARISON\n")
    f.write("-" * 40 + "\n")
    f.write(results_df.to_string(index=False))
    f.write(f"\n\nRecommended model: {best_model_name}\n\n")

    f.write("PHASE 6 -- HYPERPARAMETER TUNING (RF)\n")
    f.write("-" * 40 + "\n")
    f.write(f"Best params: {grid.best_params_}\n")
    f.write(f"Best CV F1  : {grid.best_score_:.4f}\n")
    f.write(f"Test Accuracy : {acc_tuned:.4f}  (delta {acc_tuned-acc_base:+.4f})\n")
    f.write(f"Test F1 Score : {f1_tuned:.4f}  (delta {f1_tuned-f1_base:+.4f})\n\n")

    f.write("PHASE 7 -- FEATURE IMPORTANCE\n")
    f.write("-" * 40 + "\n")
    f.write(feat_df.to_string(index=False))
    f.write("\n\n")

    f.write("PHASE 8 -- MODEL SAVING\n")
    f.write("-" * 40 + "\n")
    f.write(f"Model  : {model_path}\n")
    f.write(f"Scaler : {scaler_path}\n")

print(f"  [OK] Report saved to {REPORT_FILE}")
print("\n[COMPLETE] train.py finished -- all 8 phases done.")