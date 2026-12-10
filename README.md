# WeatherIQ — Weather Intelligence and Predictive Analytics

WeatherIQ is a Python-based weather intelligence platform that integrates real-time weather monitoring, air quality analysis, weather forecasting, historical analytics and machine learning into an interactive Streamlit dashboard.

The application uses Open-Meteo APIs for weather data and Scikit-learn for temperature prediction and anomaly detection, featuring a modern Black Frosted Glass interface.

## Live Demo

[Launch WeatherIQ](https://weatheriq.streamlit.app/)


## Features

### Real-Time Weather Monitoring
- City-based monitoring of temperature, humidity, wind speed, wind direction and surface pressure.
- Dynamic weather icons and weather-dependent lighting.
- Manual and automatic refresh with timezone-aware timestamps.

### Air Quality Analysis
- Interactive US AQI gauge with health-based classification.
- Monitoring of PM2.5, PM10, CO, NO₂, SO₂ and ozone.
- Category-specific health recommendations.

### Weather Forecasting
- 24-hour hourly and seven-day weather forecasts.
- Interactive temperature, humidity, precipitation and wind speed visualizations.
- Weekly weather summary, UV index, sunrise and sunset timings.

### Historical Weather Analytics
- Custom historical date range selection and descriptive statistics.
- Interactive daily, monthly and yearly weather trend analysis.
- Historical dataset exploration and CSV exports.

### Multi-City Comparison
- Compare two to five cities using horizontally scrollable weather cards.
- Interactive temperature, humidity, wind speed and AQI comparisons.
- Automatic identification of the hottest city, coldest city and city with the lowest AQI.

### Machine Learning and Predictive Analytics
- Independent historical data loading and temperature prediction using Linear Regression and Random Forest.
- Model evaluation using MAE, RMSE and R² against a persistence baseline.
- Multivariate weather anomaly detection using Isolation Forest.

### User Interface and Architecture
- Black Frosted Glass theme with translucent cards and ambient lighting.
- Compact, responsive dashboard layouts and reusable UI components.
- Centralized CSS, shared utilities and modular dashboard routing.

### Performance and Reliability
- API response caching, automatic HTTP retries and session-based data persistence.
- Independent ML caching and conditional analysis execution.
- Network error handling and CSV exports across dashboards.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web dashboard |
| HTML and CSS | Custom UI components and styling |
| Pandas | Data processing and analysis |
| NumPy | Numerical computing and feature engineering |
| Plotly | Interactive data visualization |
| Scikit-learn | Machine learning and anomaly detection |
| Requests | REST API integration |
| urllib3 | HTTP retry configuration |
| Open-Meteo | Weather and air quality data |
| Git and GitHub | Version control |

## Application Architecture

```text
User
  |
Streamlit Dashboard / CLI
  |
  +-- Application Controller
  |     +-- Sidebar Navigation
  |     +-- City Search and Refresh
  |     +-- Dashboard Routing
  |
  +-- Dashboard Modules
  |     +-- Current Weather
  |     +-- Air Quality
  |     +-- Weather Forecasts
  |     +-- Historical Analytics
  |     +-- City Comparison
  |     +-- ML Insights
  |
  +-- Shared UI Components and Styling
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
│   ├── components.py
│   ├── formatting.py
│   ├── theme.css
│   ├── styles.py
│   ├── weather_icons.py
│   ├── charts.py
│   ├── exports.py
│   ├── session.py
│   ├── cache.py
│   ├── http.py
│   └── refresh.py
├── data/
├── screenshots/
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

The application predicts daily mean temperature using nine engineered features derived from historical weather observations and calendar information.

| Feature | Description |
|---|---|
| temp_lag_1 | Previous day's temperature |
| temp_lag_3 | Temperature three days earlier |
| temp_lag_7 | Temperature seven days earlier |
| rolling_mean_7 | Seven-day rolling mean |
| rolling_std_7 | Seven-day rolling standard deviation |
| month_sin | Cyclical month encoding |
| month_cos | Cyclical month encoding |
| day_sin | Cyclical day-of-year encoding |
| day_cos | Cyclical day-of-year encoding |

### Models and Evaluation

- Linear Regression
- Random Forest Regression
- Persistence Baseline

Models are evaluated using a chronological 80:20 train-test split and MAE, RMSE and R² metrics. Lag features and rolling statistics use preceding observations to prevent target leakage.

Predictions correspond to the day following the latest observation in the loaded historical dataset.

### Anomaly Detection

Isolation Forest identifies unusual historical observations using seven weather variables:

- Maximum, minimum and mean temperature.
- Precipitation.
- Maximum wind speed.
- Mean relative humidity.
- Mean surface pressure.

Detected observations are ranked according to their anomaly scores. These represent statistical outliers rather than verified extreme weather events.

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

WeatherIQ uses the following Open-Meteo APIs:

- [Weather Forecast API](https://open-meteo.com/en/docs)
- [Air Quality API](https://open-meteo.com/en/docs/air-quality-api)
- [Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)
- [Geocoding API](https://open-meteo.com/en/docs/geocoding-api)

Weather and air quality data are provided by Open-Meteo.

## Future Scope

- Advanced weather prediction models.
- Location-based weather alerts.

## Author

**Ravindra Singh**

- GitHub: [SinghRavindr](https://github.com/SinghRavindr)