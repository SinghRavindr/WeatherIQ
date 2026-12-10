import pandas as pd


# Format numerical values safely
def format_value(value, unit="", decimals=1, thousands=False):

    if pd.isna(value):
        return "N/A"

    number_format = f",.{decimals}f" if thousands else f".{decimals}f"

    return f"{format(value, number_format)}{unit}"


# Convert wind degrees into compass direction
def get_wind_direction(degrees):

    if pd.isna(degrees):
        return "N/A"

    directions = [
        "N", "NE", "E", "SE",
        "S", "SW", "W", "NW"
    ]

    return directions[int((degrees + 22.5) // 45) % 8]


# Generate safe city filenames
def get_city_filename(city):
    return city.lower().strip().replace(" ", "_")


# Format city and country
def get_location_name(location):

    city = location["name"]
    country = location.get("country")

    return f"{city}, {country}" if country else city