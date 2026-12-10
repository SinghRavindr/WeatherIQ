import pandas as pd


# WMO weather condition codes
WEATHER_CODES = {
    0: ("Clear Sky", "☀️"),
    1: ("Mainly Clear", "🌤️"),
    2: ("Partly Cloudy", "⛅"),
    3: ("Overcast", "☁️"),

    45: ("Fog", "🌫️"),
    48: ("Freezing Fog", "🌫️"),

    51: ("Light Drizzle", "🌦️"),
    53: ("Moderate Drizzle", "🌦️"),
    55: ("Heavy Drizzle", "🌧️"),

    56: ("Light Freezing Drizzle", "🌨️"),
    57: ("Heavy Freezing Drizzle", "🌨️"),

    61: ("Light Rain", "🌦️"),
    63: ("Moderate Rain", "🌧️"),
    65: ("Heavy Rain", "🌧️"),

    66: ("Light Freezing Rain", "🌨️"),
    67: ("Heavy Freezing Rain", "🌨️"),

    71: ("Light Snowfall", "🌨️"),
    73: ("Moderate Snowfall", "❄️"),
    75: ("Heavy Snowfall", "❄️"),
    77: ("Snow Grains", "❄️"),

    80: ("Light Rain Showers", "🌦️"),
    81: ("Moderate Rain Showers", "🌧️"),
    82: ("Heavy Rain Showers", "🌧️"),

    85: ("Light Snow Showers", "🌨️"),
    86: ("Heavy Snow Showers", "❄️"),

    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with Light Hail", "⛈️"),
    99: ("Thunderstorm with Heavy Hail", "⛈️")
}


# Retrieve weather condition and emoji
def get_weather_condition(weather_code, is_day=1):

    if pd.isna(weather_code):
        return "Unknown Weather", "❔"

    condition, emoji = WEATHER_CODES.get(
        weather_code,
        ("Unknown Weather", "❔")
    )

    # Nighttime weather conditions
    if pd.notna(is_day) and is_day == 0:

        if weather_code == 0:
            return "Clear Night", "🌙"

        elif weather_code == 1:
            return "Mainly Clear Night", "🌙"

        elif weather_code == 2:
            return "Partly Cloudy Night", "☁️"

    return condition, emoji


# Retrieve only the weather emoji
def get_weather_emoji(weather_code, is_day=1):

    condition, emoji = get_weather_condition(
        weather_code, is_day
    )

    return emoji


# Retrieve only the weather description
def get_weather_description(weather_code, is_day=1):

    condition, emoji = get_weather_condition(
        weather_code, is_day
    )

    return condition