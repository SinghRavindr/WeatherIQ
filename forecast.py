import pandas as pd

from utils.http import get_request


# Retrieve 24-hour weather forecast
def get_hourly_forecast(latitude, longitude):

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,

        "hourly": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "precipitation_probability,"
            "wind_speed_10m,"
            "apparent_temperature,"
            "weather_code,"
            "is_day"
        ),

        "forecast_hours": 24,
        "timezone": "auto"
    }

    response = get_request(
        url,
        params=params,
        timeout=10
    )

    data = response.json()

    df = pd.DataFrame(data["hourly"])

    df["time"] = pd.to_datetime(df["time"])

    return df


# Retrieve 7-day weather forecast
def get_daily_forecast(latitude, longitude):

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,

        "daily": (
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_sum,"
            "precipitation_probability_max,"
            "sunrise,"
            "sunset,"
            "wind_speed_10m_max,"
            "weather_code,"
            "uv_index_max"
        ),

        "forecast_days": 7,
        "timezone": "auto"
    }

    response = get_request(
        url,
        params=params,
        timeout=10
    )

    data = response.json()

    df = pd.DataFrame(data["daily"])

    df["time"] = pd.to_datetime(df["time"])
    df["sunrise"] = pd.to_datetime(df["sunrise"])
    df["sunset"] = pd.to_datetime(df["sunset"])

    return df