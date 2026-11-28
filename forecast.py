# forecast hourly 

import requests
import pandas as pd 

def get_hourly_forecast(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,wind_speed_10m",
        "forecast_hours": 24,
        "timezone": "auto"
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()  # Raise an exception for HTTP errors   

    data = response.json() 

    df = pd.DataFrame(data["hourly"])

    df["time"] = pd.to_datetime(df["time"])

    return df 


# daily forecast 

def get_daily_forecast(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,sunrise,sunset,wind_speed_10m_max",
        "forecast_days": 7,
        "timezone": "auto"
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()  # Raise an exception for HTTP errors

    data = response.json()

    df = pd.DataFrame(data["daily"])

    df["time"] = pd.to_datetime(df["time"])
    df["sunrise"] = pd.to_datetime(df["sunrise"])
    df["sunset"] = pd.to_datetime(df["sunset"])

    return df




if __name__ == "__main__":
    latitude = 28.65195
    longitude = 77.23149

    forecast_df = get_hourly_forecast(latitude, longitude)

    print("\nHourly Forecast:")
    print(forecast_df)

    daily_forecast_df = get_daily_forecast(latitude, longitude)
    print("\nDaily Forecast:")
    print(daily_forecast_df)
