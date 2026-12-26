
import os
import json
import joblib
import numpy as np
import pandas as pd

from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo


# ==========================================
# 1. FILE PATHS
# ==========================================

MODEL_PATH = os.getenv(
    "HGB_MODEL_PATH",
    "hist_gradient_boosting.pkl"
)

DATA_URL = (
    "https://" + "raw.githubusercontent.com/"
    + "Ehsanklhora/Pakistan-Smog-Intelligence-Early-Warning-System/"
    + "main/data/Pakistan_Smog_Pollution_Weather_Combined.csv"
)

DATA_SOURCE = os.getenv("SMOG_DATA_SOURCE", DATA_URL)

OUTPUT_DIR = Path(
    os.getenv("SMOG_OUTPUT_DIR", "smog_outputs")
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOAD MODEL AND DATASET
# ==========================================

print("Loading HGB Model...")

hgb_model = joblib.load(MODEL_PATH)

print("HGB Model Loaded Successfully!")

print("\nLoading Dataset...")

live_df = pd.read_csv(DATA_SOURCE)

print("Dataset Loaded Successfully!")
print("Dataset Shape:", live_df.shape)
print("Total Cities:", live_df["city"].nunique())


# ==========================================
# 3. FEATURE ENGINEERING
# ==========================================

live_df["time"] = pd.to_datetime(live_df["time"])

live_df = live_df.sort_values(
    ["city", "time"]
).copy()

lag_features = [
    "pm2_5",
    "pm10",
    "us_aqi",
    "temperature_2m",
    "relative_humidity_2m",
    "wind_speed_10m",
    "precipitation"
]

lag_hours = [1, 3, 6, 12, 24]

for feature in lag_features:
    for lag in lag_hours:
        live_df[f"{feature}_lag_{lag}h"] = (
            live_df.groupby("city")[feature].shift(lag)
        )


# Time features

live_df["hour"] = live_df["time"].dt.hour
live_df["day_of_week"] = live_df["time"].dt.dayofweek
live_df["month"] = live_df["time"].dt.month

live_df["is_weekend"] = (
    live_df["day_of_week"].isin([5, 6]).astype(int)
)

live_df["hour_sin"] = np.sin(
    2 * np.pi * live_df["hour"] / 24
)

live_df["hour_cos"] = np.cos(
    2 * np.pi * live_df["hour"] / 24
)

live_df["month_sin"] = np.sin(
    2 * np.pi * live_df["month"] / 12
)

live_df["month_cos"] = np.cos(
    2 * np.pi * live_df["month"] / 12
)


# ==========================================
# 4. EXACT 49 TRAINING FEATURES
# ==========================================

base_features = [
    "pm2_5",
    "pm10",
    "us_aqi",
    "temperature_2m",
    "relative_humidity_2m",
    "wind_speed_10m",
    "precipitation",
    "hour_sin",
    "hour_cos",
    "day_of_week",
    "is_weekend",
    "month_sin",
    "month_cos",
    "city"
]

lag_columns = [
    f"{feature}_lag_{lag}h"
    for feature in lag_features
    for lag in lag_hours
]

feature_columns = base_features + lag_columns

if len(feature_columns) != 49:
    raise ValueError("Expected exactly 49 features.")

model_features = list(hgb_model.feature_names_in_)

print("SCRIPT FEATURE COUNT:", len(feature_columns))
print("MODEL FEATURE COUNT:", len(model_features))
print("SCRIPT AND MODEL MATCH:", feature_columns == model_features)

for i, (a, b) in enumerate(zip(feature_columns, model_features)):
    if a != b:
        print("FIRST MISMATCH:", i, repr(a), repr(b))
        break

if feature_columns != model_features:
    raise ValueError(
        "Feature names or order do not match the trained HGB model."
    )


# Latest valid record per city

latest_city_data = (
    live_df
    .dropna(subset=feature_columns)
    .sort_values("time")
    .groupby("city")
    .tail(1)
    .copy()
)

if latest_city_data["city"].nunique() != 10:
    raise ValueError(
        "Expected 10 cities with valid features. "
        f"Found {latest_city_data['city'].nunique()}."
    )

X_live = latest_city_data[feature_columns]

if X_live.isnull().sum().sum() > 0:
    raise ValueError("Missing values found in live features.")

print("\nLive Feature Engineering Completed!")
print("Total Features:", len(feature_columns))
print("Input Shape:", X_live.shape)
print("Total Cities:", X_live["city"].nunique())


# ==========================================
# 5. HGB 24-HOUR PREDICTIONS
# ==========================================

print("\nGenerating 24-Hour AQI Predictions...")

hgb_predictions = hgb_model.predict(X_live)

if hgb_predictions.shape != (10, 24):
    raise ValueError(
        f"Unexpected prediction shape: {hgb_predictions.shape}"
    )

# Prevent negative AQI values in displayed forecasts
hgb_predictions = np.maximum(hgb_predictions, 0)

prediction_columns = [
    f"hour_{hour}_aqi"
    for hour in range(1, 25)
]

prediction_df = pd.DataFrame(
    hgb_predictions,
    columns=prediction_columns
)

prediction_df.insert(
    0,
    "city",
    latest_city_data["city"].values
)

print("HGB Predictions Generated Successfully!")
print("Prediction Shape:", hgb_predictions.shape)


# ==========================================
# 6. AQI CATEGORIES
# ==========================================

def get_aqi_category(aqi):

    if aqi <= 50:
        return "Good"

    elif aqi <= 100:
        return "Moderate"

    elif aqi <= 150:
        return "Unhealthy for Sensitive Groups"

    elif aqi <= 200:
        return "Unhealthy"

    elif aqi <= 300:
        return "Very Unhealthy"

    else:
        return "Hazardous"


def get_health_warning(category):

    warnings = {
        "Good": "Air quality is satisfactory. Enjoy outdoor activities.",

        "Moderate": "Sensitive individuals should consider limiting prolonged outdoor exertion.",

        "Unhealthy for Sensitive Groups": "Children, older adults and people with heart or lung conditions should reduce prolonged outdoor exertion.",

        "Unhealthy": "Everyone may begin to experience health effects. Sensitive groups should avoid prolonged outdoor exertion.",

        "Very Unhealthy": "Health alert: Everyone should reduce outdoor activities and avoid prolonged exertion.",

        "Hazardous": "Health emergency: Everyone should avoid outdoor activities and follow local health advisories."
    }

    return warnings[category]


# ==========================================
# 7. CITY WARNINGS
# ==========================================

warning_records = []

for _, row in prediction_df.iterrows():

    city = row["city"]

    aqi_values = row[prediction_columns].astype(float).values

    max_aqi = float(np.max(aqi_values))

    peak_hour = int(np.argmax(aqi_values)) + 1

    category = get_aqi_category(max_aqi)

    warning = get_health_warning(category)

    warning_records.append({
        "city": city,
        "max_predicted_aqi": round(max_aqi, 2),
        "peak_hour": peak_hour,
        "aqi_category": category,
        "health_warning": warning
    })


warning_df = pd.DataFrame(warning_records)

print("\nAQI Categories and Health Warnings Generated!")


# ==========================================
# 8. SAVE OUTPUT FILES
# ==========================================

prediction_df.to_csv(
    OUTPUT_DIR / "24_hour_aqi_predictions.csv",
    index=False
)

warning_df.to_csv(
    OUTPUT_DIR / "city_aqi_warnings.csv",
    index=False
)

forecast_results = {
    "generated_at": datetime.now(
        ZoneInfo("Asia/Karachi")
    ).isoformat(),

    "forecast_horizon_hours": 24,

    "total_cities": len(prediction_df),

    "predictions": prediction_df.round(2).to_dict(
        orient="records"
    ),

    "warnings": warning_df.to_dict(
        orient="records"
    )
}

with open(
    OUTPUT_DIR / "smog_forecast_results.json",
    "w"
) as file:

    json.dump(
        forecast_results,
        file,
        indent=4
    )


# ==========================================
# 9. FINAL SUMMARY
# ==========================================

print("\n================================")
print("SMOG FORECAST PIPELINE COMPLETED")
print("================================")

print("Total Cities:", len(prediction_df))
print("Forecast Hours: 24")
print("Total Predictions:", 10 * 24)

print("\nOutput Files:")

for filename in os.listdir(OUTPUT_DIR):
    print(filename)

print("\nOutput Folder:", OUTPUT_DIR)
