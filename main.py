# importing from geocoding first 
# import weather module
# handling exception 


import requests
from geocoding import get_coordinates
from weather import get_weather

city = input("Enter a city name: ").strip()

try:
    if not city:
        raise ValueError("City name cannot be empty.")
    else:
        location = get_coordinates(city)

        if location is None:
            print(f"No results found for city: {city}")

        else:
            latitude = location["latitude"]
            longitude = location["longitude"]

            weather_data = get_weather(latitude, longitude)

            print("\n-- Weather Data --")
            print("City:", location["name"])
            print("Country:", location["country"])
            print("Latitude:", latitude)
            print("Longitude:", longitude)
            print("Temperature (°C):", weather_data["temperature_2m"])
            print("Relative Humidity (%):", weather_data["relative_humidity_2m"])
            print("Apparent Temperature (°C):", weather_data["apparent_temperature"])
            print("Wind Speed (km/h):", weather_data["wind_speed_10m"])
            print("-------------------")

except requests.exceptions.Timeout:
    print("Request timed out. Please try again later.")
except requests.exceptions.ConnectionError:
    print("Connection error occurred. Please check your internet connection.")
except requests.exceptions.HTTPError as http_err:
    print(f"HTTP error occurred: {http_err}")
except requests.exceptions.RequestException as req_err:
    print(f"An error occurred while making the request: {req_err}")
