# get historical data 

import requests
import pandas as pd 

def get_historical_data(latitude, longitude, start_date, end_date):
    url = "https://archive-api.open-meteo.com/v1/archive"

    params = {
        "latitude": latitude, 
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_max,temperature_2m_min,temperature_2m_mean,precipitation_sum,wind_speed_10m_max,relative_humidity_2m_mean,surface_pressure_mean",
        "timezone": "auto"
    }

    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()  # Raise an exception for HTTP errors

    data = response.json()

    df = pd.DataFrame(data["daily"])

    df["time"] = pd.to_datetime(df["time"])
    return df

if __name__ == "__main__":
    latitude = 28.65195
    longitude = 77.23149
    start_date = "2020-01-01"
    end_date = "2025-12-31"

    historical_data = get_historical_data(latitude, longitude, start_date, end_date)
    print(historical_data)
    print("Dataset Shape:", historical_data.shape)

    historical_data.to_csv("data/delhi_historical.csv", index=False)
    print("Dataset saved successfully.")