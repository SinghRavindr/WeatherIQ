from utils.http import get_request


def get_aqi(latitude, longitude):

    url = "https://air-quality-api.open-meteo.com/v1/air-quality"

    params = {
        "latitude": latitude,
        "longitude": longitude,

        "current": (
            "us_aqi,"
            "pm2_5,"
            "pm10,"
            "carbon_monoxide,"
            "nitrogen_dioxide,"
            "sulphur_dioxide,"
            "ozone"
        ),

        "timezone": "auto"
    }

    response = get_request(
        url,
        params=params,
        timeout=10
    )

    data = response.json()

    return data.get("current")


# Classify AQI according to US AQI standards
def classify_aqi(aqi_value):

    if aqi_value is None or aqi_value < 0:
        return "No data available"

    elif aqi_value <= 50:
        return "Good"

    elif aqi_value <= 100:
        return "Moderate"

    elif aqi_value <= 150:
        return "Unhealthy for Sensitive Groups"

    elif aqi_value <= 200:
        return "Unhealthy"

    elif aqi_value <= 300:
        return "Very Unhealthy"

    else:
        return "Hazardous"