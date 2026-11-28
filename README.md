# WeatherIQ — Weather Intelligence System

A Python-based weather application that retrieves current weather information for cities worldwide using Open-Meteo APIs.

## Current Features
- Search weather by city name.
- Retrieve geographical coordinates using the Geocoding API.
- Display temperature, humidity, wind speed and feels-like temperature.
- Handle invalid city names, network errors and API failures.

## Technology Stack
- Python
- Requests
- REST APIs
- JSON
- Open-Meteo API

## Installation

```bash
python -m venv venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the Application

```bash
python main.py
```

## Upcoming Features
- Air Quality Index monitoring
- Hourly and 7-day weather forecasts
- Historical weather analysis
- Interactive Streamlit dashboard
- FastAPI backend
- Database integration
- Machine learning-based forecasting
- Automated weather alerts