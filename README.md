# WeatherIQ — Weather Intelligence and Predictive Analytics

WeatherIQ is a Python-based weather intelligence platform that integrates real-time weather monitoring, air quality analysis, weather forecasting, historical data analytics and machine learning into an interactive Streamlit dashboard.

The application uses Open-Meteo APIs to retrieve weather data and Scikit-learn to generate independent temperature predictions and detect unusual weather observations.

## Features

### Real-Time Weather Monitoring
- City-based weather search.
- Current temperature, apparent temperature, humidity and wind speed.
- Manual and automatic weather refresh.
- Timezone-aware refresh timestamps.

### Air Quality Analysis
- US Air Quality Index monitoring.
- Interactive AQI gauge with health-based classification.
- Monitoring of PM2.5, PM10, CO, NO₂, SO₂ and ozone.

### Weather Forecasting
- 24-hour hourly weather forecast.
- Seven-day weather forecast.
- Temperature, humidity, precipitation and wind speed visualization.
- Sunrise and sunset timings.

### Historical Weather Analytics
- Custom historical date range selection.
- Descriptive statistical analysis.
- Monthly and yearly weather trends.
- Interactive temperature, rainfall and humidity visualizations.

### Multi-City Comparison
- Compare up to five cities simultaneously.
- Temperature, humidity, wind speed and AQI comparison.
- Automatic identification of the hottest city, coldest city and city with the lowest AQI.

### Machine Learning and Predictive Analytics
- Next-day mean temperature prediction using Linear Regression and Random Forest Regression.
- Persistence baseline for performance benchmarking.
- Lag features, rolling statistics and cyclical seasonal encoding.
- Chronological 80:20 train-test split.
- Model evaluation using MAE, RMSE and R².
- Actual versus predicted temperature visualization.
- Multivariate weather anomaly detection using Isolation Forest.
- Configurable anomaly detection threshold.

### Performance and Reliability
- API response caching with configurable expiration times.
- Independent caching for temperature prediction and anomaly detection.
- Automatic HTTP retries with exponential backoff.
- Session-based data persistence.
- Error handling for network and API failures.
- CSV export for forecasts, historical datasets, comparisons and machine learning results.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web dashboard |
| Pandas | Data processing and analysis |
| NumPy | Numerical computing and feature engineering |
| Plotly | Interactive data visualization |
| Scikit-learn | Machine learning and anomaly detection |
| Requests | REST API integration |
| Open-Meteo | Weather and air quality data |
| Git and GitHub | Version control |

## Application Architecture

```text
User
  |
Streamlit Dashboard / CLI
  |
  +-- Dashboard Modules
  |     +-- Current Weather
  |     +-- Air Quality
  |     +-- Forecasts
  |     +-- Historical Analytics
  |     +-- City Comparison
  |     +-- ML Insights
  |
  +-- Caching and Session Management
  |
  +-- Weather API Modules
  |     |
  |     HTTP Retry Layer
  |     |
  |     Open-Meteo APIs
  |
  +-- Data Analytics and Machine Learning
        +-- Data Preprocessing
        +-- Feature Engineering
        +-- Temperature Prediction
        +-- Anomaly Detection
```

## Project Structure

```text
WeatherIQ/
├── .streamlit/
│   └── config.toml
├── dashboard/
│   ├── __init__.py
│   ├── current_weather.py
│   ├── air_quality.py
│   ├── hourly_forecast.py
│   ├── daily_forecast.py
│   ├── historical_analytics.py
│   ├── city_comparison.py
│   └── ml_dashboard.py
├── ml/
│   ├── __init__.py
│   ├── preprocessing.py
│   ├── prediction.py
│   └── anomaly.py
├── utils/
│   ├── __init__.py
│   ├── charts.py
│   ├── exports.py
│   ├── session.py
│   ├── cache.py
│   ├── http.py
│   └── refresh.py
├── data/
│   ├── delhi_historical.csv
│   ├── monthly_trends.csv
│   └── yearly_trends.csv
├── app.py
├── main.py
├── geocoding.py
├── weather.py
├── aqi.py
├── forecast.py
├── historical.py
├── analytics.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Machine Learning Methodology

### Temperature Prediction

The application predicts daily mean temperature using nine engineered features derived from historical temperature observations and calendar information.

| Feature | Description |
|---|---|
| temp_lag_1 | Temperature one day before the prediction date |
| temp_lag_3 | Temperature three days before the prediction date |
| temp_lag_7 | Temperature seven days before the prediction date |
| rolling_mean_7 | Mean temperature over the preceding seven days |
| rolling_std_7 | Temperature standard deviation over the preceding seven days |
| month_sin | Cyclical month encoding |
| month_cos | Cyclical month encoding |
| day_sin | Cyclical day-of-year encoding |
| day_cos | Cyclical day-of-year encoding |

### Models

- Linear Regression
- Random Forest Regression
- Persistence Baseline

Models are evaluated using a chronological train-test split to preserve temporal ordering. Lag features and rolling statistics use only preceding observations to prevent target leakage.

### Evaluation Metrics

- Mean Absolute Error (MAE)
- Root Mean Squared Error (RMSE)
- Coefficient of Determination (R²)

Model performance is compared against the persistence baseline rather than relying solely on R².

### Anomaly Detection

Isolation Forest identifies unusual historical observations using seven weather variables:

- Maximum temperature
- Minimum temperature
- Mean temperature
- Precipitation
- Maximum wind speed
- Mean relative humidity
- Mean surface pressure

Detected observations are ranked according to their anomaly scores.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/SinghRavindr/WeatherIQ.git
cd WeatherIQ
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the Streamlit application

```bash
python -m streamlit run app.py
```

### 6. Run the command-line application (optional)

```bash
python main.py
```

## API Data Sources

WeatherIQ uses the following