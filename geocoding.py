from utils.http import get_request


def get_coordinates(city):

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city,
        "count": 1
    }

    response = get_request(
        url,
        params=params,
        timeout=10
    )

    data = response.json()

    if "results" not in data or not data["results"]:
        return None

    return data["results"][0]