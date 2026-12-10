from utils.http import get_request


def get_weather(lat, lon):

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": lat,
        "longitude": lon,

        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "wind_speed_10m,"
            "weather_code,"
            "is_day,"
            "surface_pressure,"
            "wind_direction_10m"
        ),

        "timezone": "auto"
    }

    response = get_request(
        url,
        params=params,
        timeout=10
    )

    data = response.json()

    return data["current"]