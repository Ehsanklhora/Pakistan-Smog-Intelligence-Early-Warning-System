# Pakistan Smog Intelligence & Early Warning System 🇵🇰

### A Machine Learning Project for Monitoring Air Pollution and Predicting the Next 24 Hours of AQI in Pakistan

## 1. About the Project

I built this project to understand air pollution in Pakistan and explore how Machine Learning can help predict future air quality.

The system collects air pollution and weather data for 10 major cities in Pakistan. It combines this data, stores it in a historical dataset, and uses a trained Machine Learning model to predict the AQI for the next 24 hours.

It also checks the predicted AQI levels and generates simple health warnings so people can understand when air quality may become unhealthy.

One of the main goals was to make the whole process automatic. I used GitHub Actions so that the system can collect new data and generate updated forecasts every day without manually running the notebooks.

## 2. Why I Built This Project

Smog and air pollution are major problems in different parts of Pakistan, especially during the winter season.

People often want to know:
- How polluted is the air in their city?
- What are the PM2.5 and PM10 levels?
- What is the current AQI?
- How does weather relate to air pollution?
- What might the air quality look like over the next 24 hours?

I wanted to build a project that could help answer these questions using real environmental data and Machine Learning.

## 3. Cities Included in This Project

Currently, the system covers 10 cities:

1. Lahore
2. Karachi
3. Islamabad
4. Peshawar
5. Faisalabad
6. Multan
7. Quetta
8. Gujranwala
9. Rawalpindi
10. Hyderabad

The coordinates of these cities are stored in `src/city_config.py`.

## 4. Where Does the Data Come From?

I used Open-Meteo APIs to collect air pollution and weather information.

### Air Quality Data

Source: [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api)

The project collects:

- PM2.5
- PM10
- US AQI

The air quality source uses CAMS Global data.

### Weather Data

Source: [Open-Meteo Weather API](https://open-meteo.com/en/docs)

The project collects:

- Temperature
- Relative Humidity
- Wind Speed
- Precipitation

I combined both sources using the city name and timestamp so that pollution and weather information could be used together.

## 5. Data Collection Pipeline

I created a separate Python script for collecting and updating the data.

File: `src/update_data.py`

The script performs these tasks:

1. Reads the list of cities and their coordinates.
2. Sends requests to the air quality API.
3. Collects weather information from the weather API.
4. Matches both datasets using timestamps.
5. Combines the collected information.
6. Checks the data for missing or invalid values.
7. Checks for duplicate city and timestamp records.
8. Adds only new records to the existing CSV file.
9. Saves the updated dataset.

The automated collection process requests recent hourly data using a seven-day collection window. Duplicate checking prevents previously stored observations from being added again.

### Historical Dataset

The combined dataset is stored in:

`data/Pakistan_Smog_Pollution_Weather_Combined.csv`

It contains nine columns:

| Column | Description |
|---|---|
| city | Name of the city |
| time | Date and time |
| pm2_5 | PM2.5 level |
| pm10 | PM10 level |
| us_aqi | Air Quality Index |
| temperature_2m | Temperature |
| relative_humidity_2m | Relative humidity |
| wind_speed_10m | Wind speed |
| precipitation | Rainfall or precipitation |

During development, the dataset contained approximately 176,160 records from all 10 cities. It continues to receive new records through automation.

## 6. Automating Data Collection with GitHub Actions

After creating the data collection script, I wanted it to run automatically instead of executing it manually every day.

For this purpose, I used GitHub Actions.

Workflow file:

`.github/workflows/update_data.yml`

The workflow is scheduled to run daily at 20:00 UTC, which is approximately 1:00 AM in Pakistan.

It can also be started manually using the Run workflow option.

### What Happens Automatically?

When the workflow starts:

1. GitHub checks out the repository.
2. Python 3.13 is installed.
3. Required libraries are installed.
4. The data collection script runs.
5. The historical CSV file is updated.
6. The Machine Learning prediction script runs.
7. New 24-hour AQI forecasts are generated.
8. AQI categories and health warnings are created.
9. Updated data and forecast files are committed to GitHub.

This allows the system to update its dataset and forecasts without requiring me to open Google Colab every day.

## 7. Data Preprocessing and Feature Engineering

Before training the Machine Learning models, I worked on preparing the dataset.

I created a feature engineering process to help the model understand previous pollution and weather patterns.

The final model uses 49 input features.

### Base Features

The first 14 features include:

- PM2.5
- PM10
- US AQI
- Temperature
- Relative Humidity
- Wind Speed
- Precipitation
- Hour sine and cosine
- Day of week
- Weekend indicator
- Month sine and cosine
- City

### Lag Features

I also created lag features to give the model information about previous observations.

For seven pollution and weather variables, I used these time intervals:

- Previous 1 hour
- Previous 3 hours
- Previous 6 hours
- Previous 12 hours
- Previous 24 hours

This creates:

7 variables × 5 time intervals = 35 lag features.

### Total Features

| Feature Type | Count |
|---|---:|
| Base Features | 14 |
| Lag Features | 35 |
| **Total** | **49** |

I generated these features separately for each city so that the historical records of different cities would not get mixed together.

The same feature structure is used during model training and live prediction.

## 8. Machine Learning Models

After preparing the data, I trained and compared three regression models.

The models were:

1. Random Forest Regressor
2. Extra Trees Regressor
3. HistGradientBoosting Regressor

I used a chronological 80/20 train-test split to evaluate their performance.

### Model Comparison

| Model | MAE | RMSE | R² Score |
|---|---:|---:|---:|
| Random Forest | 8.7761 | 13.5310 | 0.9167 |
| Extra Trees | 8.6748 | 13.4126 | 0.9179 |
| HistGradientBoosting | 8.7199 | **13.3259** | **0.9195** |

### Which Model Did I Select?

I selected **HistGradientBoosting Regressor (HGB)** for the final prediction system.

Although Extra Trees achieved a slightly lower MAE, HGB performed better in RMSE and R².

Its evaluation results were:

- MAE: 8.7199
- RMSE: 13.3259
- R² Score: 0.9195

I saved the trained model as:

`hist_gradient_boosting.pkl`

The final automated prediction pipeline uses this model only.

## 9. How the 24-Hour Prediction Pipeline Works

After training and saving the model, I created another Python script to generate predictions using the latest available dataset.

File:

`prediction_pipeline.py`

This script handles feature engineering, prediction, AQI classification, health warnings, and output generation.

### Prediction Process

1. Loads the saved HGB model.
2. Reads the latest historical dataset.
3. Sorts the data by city and timestamp.
4. Creates the required 49 features.
5. Selects the latest valid record for each city.
6. Checks that all model features are available.
7. Sends the data to the HGB model.
8. Generates the next 24 hourly AQI predictions.

The model generates 24 predictions for each city.

| Description | Result |
|---|---:|
| Cities | 10 |
| Features per city | 49 |
| Forecast hours | 24 |
| Total predictions | 240 |

The prediction output has a shape of `(10, 24)`.

These values are Machine Learning forecasts, not actual future measurements.

## 10. AQI Categories and Health Warnings

After generating the predictions, I added an AQI classification system.

It divides the predicted AQI values into six categories.

| AQI Range | Category |
|---|---|
| 0–50 | Good |
| 51–100 | Moderate |
| 101–150 | Unhealthy for Sensitive Groups |
| 151–200 | Unhealthy |
| 201–300 | Very Unhealthy |
| 301–500 | Hazardous |

The system also checks the maximum predicted AQI for each city and identifies the hour when that maximum is expected.

Based on the category, it generates a health warning.

For example:

- Good: Air quality is satisfactory.
- Moderate: Sensitive people should consider limiting prolonged outdoor activity.
- Unhealthy for Sensitive Groups: Children, older adults, and people with heart or lung conditions should reduce prolonged outdoor activity.
- Unhealthy: Everyone may begin to experience health effects.
- Very Unhealthy: Everyone should reduce outdoor activities.
- Hazardous: Everyone should avoid outdoor activities and follow official health advisories.

These warnings provide general information and are not a replacement for official health advice.

## 11. Generated Output Files

The prediction script creates three files inside the `smog_outputs` folder.

### 1. 24_hour_aqi_predictions.csv

Contains the next 24 hourly AQI predictions for all 10 cities.

### 2. city_aqi_warnings.csv

Contains:

- City name
- Maximum predicted AQI
- Peak forecast hour
- AQI category
- Health warning

### 3. smog_forecast_results.json

Stores the forecast results in JSON format for future use in applications and dashboards.

All three files are updated through the automated GitHub Actions workflow.

## 12. Tools and Technologies Used

Here are the main tools and technologies I used while developing this project.

| Technology | Purpose |
|---|---|
| Python 3.13 | Main programming language |
| Google Colab | Data collection and ML development |
| Pandas | Data handling and processing |
| NumPy | Numerical operations |
| Scikit-learn | Machine Learning models |
| Joblib | Saving and loading the trained model |
| Requests | API requests |
| Open-Meteo APIs | Air quality and weather data |
| CAMS Global | Air quality data source |
| GitHub | Project hosting and version control |
| GitHub Actions | Daily automation |
| CSV | Historical data and forecast storage |
| JSON | Structured forecast output |

### Python Dependencies

```text
pandas==3.1.2
requests==2.34.2
numpy==2.4.6
scikit-learn==1.6.1
joblib==1.6.0
```

## 13. Project Folder Structure

The repository is organized into different folders to keep the project easy to understand and maintain.

```text
Pakistan-Smog-Intelligence-Early-Warning-System/
│
├── .github/
│   └── workflows/
│       └── update_data.yml
│
├── data/
│   └── Pakistan_Smog_Pollution_Weather_Combined.csv
│
├── notebooks/
│   ├── README.md
│   ├── Data Collection Notebook.ipynb
│   └── ML Development Notebook.ipynb
│
├── src/
│   ├── city_config.py
│   └── update_data.py
│
├── smog_outputs/
│   ├── 24_hour_aqi_predictions.csv
│   ├── city_aqi_warnings.csv
│   └── smog_forecast_results.json
│
├── hist_gradient_boosting.pkl
├── prediction_pipeline.py
├── requirements.txt
└── README.md
```

The notebook names shown above are descriptive. The actual filenames may be different.

## 14. How to Run the Project

If you want to run the project on your own computer, follow these steps.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Ehsanklhora/Pakistan-Smog-Intelligence-Early-Warning-System.git
```

### Step 2: Open the Project Folder

```bash
cd Pakistan-Smog-Intelligence-Early-Warning-System
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Environment

For Windows:

```bash
venv\Scripts\activate
```

### Step 5: Install Required Libraries

```bash
pip install -r requirements.txt
```

### Step 6: Update the Dataset

```bash
python src/update_data.py
```

### Step 7: Generate AQI Predictions

```bash
python prediction_pipeline.py
```

The generated forecast files will be saved in the `smog_outputs` folder.

## 15. Project Development Roadmap

I developed this project step by step.

| Stage | Work | Status |
|---|---|---|
| 1 | Project idea and planning | Completed |
| 2 | Selection of 10 Pakistani cities | Completed |
| 3 | City coordinates configuration | Completed |
| 4 | Historical data collection | Completed |
| 5 | Combining air quality and weather data | Completed |
| 6 | Creating the historical CSV dataset | Completed |
| 7 | Daily data collection automation | Completed |
| 8 | Data preprocessing | Completed |
| 9 | Feature engineering | Completed |
| 10 | Training three Machine Learning models | Completed |
| 11 | Model evaluation and comparison | Completed |
| 12 | Selecting and saving the HGB model | Completed |
| 13 | Building the live prediction pipeline | Completed |
| 14 | Generating 24-hour AQI forecasts | Completed |
| 15 | Creating AQI categories and health warnings | Completed |
| 16 | Integrating predictions with GitHub Actions | Completed |
| 17 | Uploading development notebooks to GitHub | Completed |
| 18 | Building an interactive dashboard | Planned |
| 19 | Deploying the dashboard online | Planned |

## 16. Future Improvements

There is still more work I would like to do on this project.

My next goals are:

- Build an interactive dashboard for all 10 cities.
- Show current pollution and weather information.
- Display 24-hour AQI forecast charts.
- Show city-wise health warnings.
- Add historical pollution trend charts.
- Compare air quality between cities.
- Deploy the dashboard online.
- Monitor model performance as new data becomes available.
- Explore improvements to the forecasting model.

## 17. Important Notes

- The project depends on data provided by Open-Meteo.
- Forecasts are based on historical pollution and weather patterns.
- Actual future AQI values may differ from model predictions.
- Historical test performance does not guarantee the same accuracy in future forecasts.
- This is an independent Machine Learning project, not an official government monitoring or warning service.
- Health messages are general guidance and should not replace official advisories.

## 18. Final Thoughts

This project helped me work on different parts of a real-world Machine Learning system, starting from collecting data and preparing a dataset to training models and generating predictions.

I also learned how to automate Python scripts using GitHub Actions instead of depending on manual execution.

The system currently collects data and generates 24-hour AQI forecasts for 10 cities in Pakistan. My next goal is to build a dashboard so that people can easily view the results.

**Thanks for visiting my project!** 🇵🇰
