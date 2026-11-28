# convert city name into latitude and longitude

import requests

def get_coordinates(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name" : city, 
        "count" : 1
    }

    response = requests.get(url, params=params, timeout=10)

    response.raise_for_status()

    data = response.json()

    if not data.get("results"):
        return None

    return data["results"][0]
    

