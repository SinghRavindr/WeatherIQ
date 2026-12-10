import streamlit as st
import pandas as pd

from html import escape
from utils.weather_icons import get_weather_condition


# Format numerical weather values
def format_value(value, unit="", decimals=0):

    if pd.isna(value):
        return "N/A"

    return f"{value:.{decimals}f}{unit}"


# Convert wind direction into compass direction
def get_wind_direction(degrees):

    if pd.isna(degrees):
        return "N/A"

    directions = [
        "N", "NE", "E", "SE",
        "S", "SW", "W", "NW"
    ]

    index = int((degrees + 22.5) // 45) % 8

    return directions[index]


# Select hero card lighting based on weather conditions
def get_weather_glow(weather_code, is_day):

    if pd.notna(is_day) and is_day == 0:
        return "rgba(100, 90, 255, 0.20)"

    if weather_code in [0, 1]:
        return "rgba(255, 190, 60, 0.18)"

    if weather_code in [2, 3]:
        return "rgba(80, 180, 230, 0.20)"

    if weather_code in [45, 48]:
        return "rgba(170, 190, 210, 0.18)"

    if weather_code in [
        51, 53, 55, 56, 57,
        61, 63, 65, 66, 67,
        80, 81, 82
    ]:
        return "rgba(30, 110, 255, 0.23)"

    if weather_code in [71, 73, 75, 77, 85, 86]:
        return "rgba(190, 230, 255, 0.20)"

    if weather_code in [95, 96, 99]:
        return "rgba(140, 80, 255, 0.24)"

    return "rgba(0, 170, 230, 0.18)"


# Display current weather dashboard
def show_current_weather(location, weather_data):

    if weather_data is None:

        st.warning("Current weather data is unavailable.")
        return

    city = escape(str(location["name"]))
    country = escape(str(location.get("country", "")))

    location_name = f"{city}, {country}" if country else city

    # Retrieve weather information
    temperature = format_value(
        weather_data.get("temperature_2m"),
        "°C",
        1
    )

    feels_like = format_value(
        weather_data.get("apparent_temperature"),
        "°C",
        1
    )

    humidity = format_value(
        weather_data.get("relative_humidity_2m"),
        "%"
    )

    wind_speed = format_value(
        weather_data.get("wind_speed_10m"),
        " km/h",
        1
    )

    pressure = format_value(
        weather_data.get("surface_pressure"),
        " hPa",
        1
    )

    wind_degrees = weather_data.get(
        "wind_direction_10m"
    )

    wind_direction = get_wind_direction(
        wind_degrees
    )

    weather_code = weather_data.get("weather_code")
    is_day = weather_data.get("is_day", 1)

    condition, emoji = get_weather_condition(
        weather_code,
        is_day
    )

    glow = get_weather_glow(
        weather_code,
        is_day
    )

    # Main weather hero card
    st.html(
        f"""
        <div class="weather-hero" style="
            background:
                radial-gradient(
                    ellipse at 85% 20%,
                    {glow},
                    transparent 60%
                ),
                linear-gradient(
                    135deg,
                    rgba(180, 220, 255, 0.10),
                    rgba(80, 140, 190, 0.025)
                );

            min-height: 280px;
            padding: 32px;
        ">

            <div style="
                font-size: 27px;
                font-weight: 650;
                color: #F1F5F9;
                margin-bottom: 5px;
            ">
                📍 {location_name}
            </div>

            <div class="muted-text">
                Current weather conditions
            </div>

            <div style="
                display: flex;
                align-items: center;
                justify-content: space-between;
                flex-wrap: wrap;
                gap: 24px;
                margin-top: 25px;
            ">

                <div>

                    <div class="weather-temperature">
                        {temperature}
                    </div>

                    <div style="
                        font-size: 19px;
                        color: #B4CCDE;
                        margin-top: 12px;
                    ">
                        Feels like {feels_like}
                    </div>

                </div>

                <div style="
                    text-align: center;
                    min-width: 180px;
                    padding: 10px 20px;
                ">

                    <div class="weather-emoji">
                        {emoji}
                    </div>

                    <div style="
                        font-size: 21px;
                        color: #F1F5F9;
                        font-weight: 500;
                        margin-top: 10px;
                    ">
                        {condition}
                    </div>

                </div>

            </div>

        </div>
        """
    )

    st.write("")

    # Essential weather metrics
    metrics = [
        (
            "💧",
            "Humidity",
            humidity,
            "Relative humidity"
        ),
        (
            "🌬️",
            "Wind Speed",
            wind_speed,
            "Current wind speed"
        ),
        (
            "🌡️",
            "Pressure",
            pressure,
            "Surface pressure"
        ),
        (
            "🧭",
            "Wind Direction",
            wind_direction,
            format_value(wind_degrees, "°")
        )
    ]

    columns = st.columns(4)

    for column, metric in zip(columns, metrics):

        icon, label, value, description = metric

        with column:

            st.html(
                f"""
                <div class="glass-card" style="
                    padding: 22px;
                    min-height: 170px;
                ">

                    <div style="
                        font-size: 32px;
                        margin-bottom: 12px;
                    ">
                        {icon}
                    </div>

                    <div style="
                        font-size: 15px;
                        color: #94AFC4;
                    ">
                        {label}
                    </div>

                    <div style="
                        font-size: clamp(22px, 2.2vw, 32px);
                        font-weight: 700;
                        color: #F1F5F9;
                        margin: 8px 0;
                    ">
                        {value}
                    </div>

                    <div class="muted-text">
                        {description}
                    </div>

                </div>
                """
            )