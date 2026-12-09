import pandas as pd

from utils.http import get_request


# Retrieve historical weather data
def get_historical_data(
    latitude,
    longitude,
    start_date,
    end_date
):

    url = "https://archive-api.open-meteo.com/v1/archive"

    params = {
        "latitude": latitude,
        "longitude": longitude,

        "start_date": start_date,
        "end_date": end_date,

        "daily": (
            "temperature_2m_max,"
            "temperature_2m_min,"
            "temperature_2m_mean,"
            "precipitation_sum,"
            "wind_speed_10m_max,"
            "relative_humidity_2m_mean,"
            "surface_pressure_mean"
        ),

        "timezone": "auto"
    }

    response = get_request(
        url,
        params=params,
        timeout=60
    )

    data = response.json()

    df = pd.DataFrame(data["daily"])

    df["time"] = pd.to_datetime(df["time"])

    return df