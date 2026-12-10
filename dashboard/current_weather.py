import streamlit as st
import pandas as pd

from utils.weather_icons import get_weather_condition

from utils.formatting import (
    format_value,
    get_wind_direction,
    get_location_name
)

from utils.components import (
    metric_card,
    weather_card,
    card_grid,
    split_layout,
    empty_state,
    render
)


# Select lighting according to weather conditions
def get_weather_glow(weather_code, is_day):

    if pd.notna(is_day) and is_day == 0:
        return "rgba(100,90,255,0.20)"

    if pd.isna(weather_code):
        return "rgba(0,127,173,0.15)"

    if weather_code in [0, 1]:
        return "rgba(251,191,36,0.21)"

    if weather_code in [2, 3]:
        return "rgba(80,180,230,0.20)"

    if weather_code in [45, 48]:
        return "rgba(170,190,210,0.18)"

    if weather_code in [
        51, 53, 55, 56, 57,
        61, 63, 65, 66, 67,
        80, 81, 82
    ]:
        return "rgba(30,110,255,0.23)"

    if weather_code in [71, 73, 75, 77, 85, 86]:
        return "rgba(190,230,255,0.20)"

    if weather_code in [95, 96, 99]:
        return "rgba(140,80,255,0.24)"

    return "rgba(0,127,173,0.15)"


# Display current weather dashboard
def show_current_weather(location, weather_data):

    if weather_data is None:
        render(empty_state(
            "🌤️",
            "Weather Unavailable",
            "Current weather data is unavailable."
        ))
        return

    location_name = get_location_name(location)

    temperature = format_value(
        weather_data.get("temperature_2m"), "°C"
    )

    feels_like = format_value(
        weather_data.get("apparent_temperature"), "°C"
    )

    humidity = format_value(
        weather_data.get("relative_humidity_2m"), "%", 0
    )

    wind_speed = format_value(
        weather_data.get("wind_speed_10m"), " km/h"
    )

    pressure = format_value(
        weather_data.get("surface_pressure"), " hPa"
    )

    wind_degrees = weather_data.get("wind_direction_10m")
    wind_direction = get_wind_direction(wind_degrees)

    weather_code = weather_data.get("weather_code")
    is_day = weather_data.get("is_day", 1)

    condition, emoji = get_weather_condition(weather_code, is_day)
    glow = get_weather_glow(weather_code, is_day)

    # Left-side weather card
    main_card = weather_card(
        location_name, temperature, feels_like,
        condition, emoji, glow
    )

    # Right-side weather metrics
    metrics = [
        metric_card(
            "💧", "Humidity", humidity,
            "Relative humidity"
        ),
        metric_card(
            "🌬️", "Wind Speed", wind_speed,
            "Current wind speed"
        ),
        metric_card(
            "🌡️", "Pressure", pressure,
            "Surface pressure"
        ),
        metric_card(
            "🧭", "Wind Direction", wind_direction,
            format_value(wind_degrees, "°", 0)
        )
    ]

    # Render complete split dashboard
    render(split_layout(
        main_card,
        card_grid(metrics, columns=2)
    ))