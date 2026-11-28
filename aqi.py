
import requests

def get_aqi(latitude, longitude):
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "us_aqi,pm2_5,pm10,carbon_monoxide,nitrogen_dioxide,sulphur_dioxide,ozone",
        "timezone": "auto"
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()  # Raise an exception for HTTP errors

    data = response.json()

    return data["current"] if "current" in data else None

# classify aqi value into categories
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


if __name__ == "__main__":
    data = get_aqi(28.65195, 77.23149)

    aqi = data["us_aqi"] if data and "us_aqi" in data else None
    print("AQI:", aqi)
    print("AQI Category:", classify_aqi(aqi))
    print("PM2.5:", data["pm2_5"] if data and "pm2_5" in data else "No data")
    print("PM10:", data["pm10"] if data and "pm10" in data else "No data")
    