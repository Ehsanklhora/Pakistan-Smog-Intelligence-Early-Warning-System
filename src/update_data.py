
import pandas as pd
import requests
import time
from pathlib import Path

from city_config import CITIES


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = (
    BASE_DIR / "data" /
    "Pakistan_Smog_Pollution_Weather_Combined.csv"
)

TEMP_FILE = (
    BASE_DIR / "data" /
    "dataset_temp.csv"
)


# API URLs
AIR_API = "https://air-quality-api.open-meteo.com/v1/air-quality"
WEATHER_API = "https://api.open-meteo.com/v1/forecast"


# Required columns
FINAL_COLUMNS = [
    "time",
    "pm2_5",
    "pm10",
    "us_aqi",
    "city",
    "temperature_2m",
    "relative_humidity_2m",
    "wind_speed_10m",
    "precipitation"
]

NUMERIC_COLUMNS = [
    "pm2_5",
    "pm10",
    "us_aqi",
    "temperature_2m",
    "relative_humidity_2m",
    "wind_speed_10m",
    "precipitation"
]


# API request with automatic retries
def api_request(url, params):

    for attempt in range(3):

        try:
            response = requests.get(
                url,
                params=params,
                timeout=90
            )

            response.raise_for_status()

            return response

        except requests.exceptions.RequestException as error:

            print(
                f"API request failed "
                f"(Attempt {attempt + 1}/3): {error}"
            )

            if attempt < 2:

                wait_time = 5 * (attempt + 1)

                print(
                    f"Retrying after {wait_time} seconds..."
                )

                time.sleep(wait_time)

            else:
                raise


# Fetch data for one city
def fetch_city_data(city, coordinates):

    latitude = coordinates["latitude"]
    longitude = coordinates["longitude"]

    common_params = {
        "latitude": latitude,
        "longitude": longitude,
        "timezone": "Asia/Karachi",
        "past_days": 7,
        "forecast_days": 0
    }

    # Fetch air pollution data
    air_params = {
        **common_params,
        "hourly": "pm2_5,pm10,us_aqi",
        "domains": "cams_global"
    }

    air_response = api_request(
        AIR_API,
        air_params
    )

    air_data = air_response.json()

    if "hourly" not in air_data:
        raise ValueError(
            f"Air quality data missing for {city}"
        )

    air_df = pd.DataFrame(
        air_data["hourly"]
    )

    # Fetch weather data
    weather_params = {
        **common_params,
        "hourly": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "wind_speed_10m,"
            "precipitation"
        )
    }

    weather_response = api_request(
        WEATHER_API,
        weather_params
    )

    weather_data = weather_response.json()

    if "hourly" not in weather_data:
        raise ValueError(
            f"Weather data missing for {city}"
        )

    weather_df = pd.DataFrame(
        weather_data["hourly"]
    )

    # Validate timestamps
    if len(air_df) != len(weather_df):

        raise ValueError(
            f"Record count mismatch for {city}"
        )

    if set(air_df["time"]) != set(weather_df["time"]):

        raise ValueError(
            f"Timestamp mismatch for {city}"
        )

    # Merge air pollution and weather
    city_df = pd.merge(
        air_df,
        weather_df,
        on="time",
        how="inner",
        validate="one_to_one"
    )

    # Add city name
    city_df["city"] = city

    # Select required columns
    city_df = city_df[FINAL_COLUMNS]

    # Check empty data
    if city_df.empty:

        raise ValueError(
            f"No combined records for {city}"
        )

    # Check missing values
    if city_df.isnull().any().any():

        raise ValueError(
            f"Missing values found in API data for {city}"
        )

    # Check numeric values
    for column in NUMERIC_COLUMNS:

        city_df[column] = pd.to_numeric(
            city_df[column],
            errors="coerce"
        )

    if city_df[NUMERIC_COLUMNS].isnull().any().any():

        raise ValueError(
            f"Invalid numeric values found for {city}"
        )

    # Check duplicate timestamps
    if city_df.duplicated(["time"]).any():

        raise ValueError(
            f"Duplicate timestamps found for {city}"
        )

    print(
        f"{city}: {len(city_df)} API records collected"
    )

    return city_df


# Main pipeline
def main():

    print("Starting Pakistan Smog Data Pipeline...")

    all_city_data = []

    # Collect data for all 10 cities
    for city, coordinates in CITIES.items():

        print(f"\nCollecting data: {city}")

        city_df = fetch_city_data(
            city,
            coordinates
        )

        all_city_data.append(city_df)

        time.sleep(1)

    # Combine all cities
    new_api_df = pd.concat(
        all_city_data,
        ignore_index=True
    )

    # Validate collected cities
    if set(new_api_df["city"].unique()) != set(CITIES.keys()):

        raise ValueError(
            "One or more cities are missing!"
        )

    # Check duplicate API records
    if new_api_df.duplicated(
        ["city", "time"]
    ).any():

        raise ValueError(
            "Duplicate API records found!"
        )

    print("\nAll 10 cities collected successfully.")

    # Read historical dataset
    if not DATA_FILE.exists():

        raise FileNotFoundError(
            "Historical dataset not found!"
        )

    historical_df = pd.read_csv(
        DATA_FILE
    )

    # Validate historical columns
    if list(historical_df.columns) != FINAL_COLUMNS:

        raise ValueError(
            "Historical dataset columns do not match!"
        )

    # Validate historical duplicates
    if historical_df.duplicated(
        ["city", "time"]
    ).any():

        raise ValueError(
            "Historical dataset contains duplicates!"
        )

    # Validate historical missing values
    if historical_df[FINAL_COLUMNS].isnull().any().any():

        raise ValueError(
            "Historical dataset contains missing values!"
        )

    # Identify only new records
    comparison = new_api_df.merge(
        historical_df[["city", "time"]],
        on=["city", "time"],
        how="left",
        indicator=True
    )

    new_records = comparison[
        comparison["_merge"] == "left_only"
    ].drop(columns=["_merge"])

    # Append new records
    updated_df = pd.concat(
        [historical_df, new_records],
        ignore_index=True
    )

    # Sort dataset
    updated_df = updated_df.sort_values(
        ["city", "time"]
    ).reset_index(drop=True)

    # Final validation
    if updated_df.duplicated(
        ["city", "time"]
    ).any():

        raise ValueError(
            "Final dataset contains duplicates!"
        )

    if set(updated_df["city"].unique()) != set(CITIES.keys()):

        raise ValueError(
            "Final dataset city validation failed!"
        )

    # Save to temporary file first
    updated_df.to_csv(
        TEMP_FILE,
        index=False
    )

    # Replace original only after successful validation
    TEMP_FILE.replace(DATA_FILE)

    print("\nPipeline completed successfully!")

    print("API records:", len(new_api_df))
    print("New records:", len(new_records))
    print("Total records:", len(updated_df))
    print("Dataset saved:", DATA_FILE)


if __name__ == "__main__":

    try:
        main()

    except Exception as error:

        print("\nPIPELINE FAILED!")
        print("Reason:", error)

        raise
