import streamlit as st
from html import escape


def safe(value):
    return escape(str(value))


# Standard metric card
def metric_card(icon, label, value, description=""):
    return f"""
    <div class="glass-card metric-card">
        <div class="metric-heading">
            <span class="metric-icon">{safe(icon)}</span>
            <span class="metric-label">{safe(label)}</span>
        </div>
        <div class="metric-value">{safe(value)}</div>
        <div class="metric-description">{safe(description)}</div>
    </div>
    """


# Horizontal metric card
def horizontal_card(icon, label, value, description=""):
    return f"""
    <div class="glass-card horizontal-card">
        <div class="horizontal-icon">{safe(icon)}</div>
        <div class="horizontal-content">
            <div class="metric-label">{safe(label)}</div>
            <div class="metric-value">{safe(value)}</div>
            <div class="metric-description">{safe(description)}</div>
        </div>
    </div>
    """


# Insight card
def insight_card(icon, label, title, value=""):
    return f"""
    <div class="glass-card insight-card">
        <div class="metric-heading">
            <span class="metric-icon">{safe(icon)}</span>
            <span class="metric-label">{safe(label)}</span>
        </div>
        <div class="insight-title">{safe(title)}</div>
        <div class="insight-value">{safe(value)}</div>
    </div>
    """


# Main weather card
def weather_card(location, temperature, feels_like,
                 condition, emoji, glow="rgba(0,127,173,0.15)"):

    return f"""
    <div class="glass-card weather-main"
         style="--weather-glow:{safe(glow)};">

        <div class="weather-location">📍 {safe(location)}</div>

        <div class="weather-main-content">
            <div class="weather-main-emoji">{safe(emoji)}</div>
            <div class="weather-main-temperature">{safe(temperature)}</div>
            <div class="weather-condition">{safe(condition)}</div>
            <div class="weather-feels-like">
                Feels like {safe(feels_like)}
            </div>
        </div>

    </div>
    """


# Reusable forecast card
def forecast_card(title, emoji, condition, temperature,
                  rain, date="", minimum="", uv="", active=False):

    card_type = "daily-card" if minimum else "hourly-card"
    active_class = "forecast-active" if active else ""

    minimum_html = (
        f'<div class="forecast-low">{safe(minimum)}</div>'
        if minimum else ""
    )

    uv_html = (
        f'<div class="muted-text forecast-uv">UV: {safe(uv)}</div>'
        if uv else ""
    )

    temperature_class = (
        "forecast-high" if minimum else "forecast-temperature"
    )

    return f"""
    <div class="forecast-card {card_type} {active_class}">
        <div class="forecast-title">{safe(title)}</div>
        <div class="forecast-date">{safe(date)}</div>
        <div class="forecast-emoji">{safe(emoji)}</div>
        <div class="{temperature_class}">{safe(temperature)}</div>
        {minimum_html}
        <div class="forecast-condition">{safe(condition)}</div>
        <div class="forecast-rain">💧 {safe(rain)}</div>
        {uv_html}
    </div>
    """


# Compact city comparison card
def city_card(city, country, emoji, condition, temperature,
              feels_like, humidity, wind_speed,
              aqi, aqi_category, aqi_color):

    return f"""
    <div class="glass-card city-card">

        <div class="city-name">{safe(city)}</div>
        <div class="city-country">{safe(country)}</div>

        <div class="city-weather">
            <div class="city-emoji">{safe(emoji)}</div>
            <div class="city-temperature">{safe(temperature)}</div>
        </div>

        <div class="city-condition">{safe(condition)}</div>
        <div class="muted-text">Feels like {safe(feels_like)}</div>

        <div class="city-details">
            <div class="city-detail-row">
                <span>💧 Humidity</span>
                <strong>{safe(humidity)}</strong>
            </div>

            <div class="city-detail-row">
                <span>🌬️ Wind Speed</span>
                <strong>{safe(wind_speed)}</strong>
            </div>
        </div>

        <div class="city-aqi" style="--aqi-color:{safe(aqi_color)};">
            <div class="city-aqi-value">AQI {safe(aqi)}</div>
            <div class="city-aqi-category">{safe(aqi_category)}</div>
        </div>

    </div>
    """


# Summary panel item
def summary_item(icon, label, value, description=""):
    return f"""
    <div class="summary-item">
        <div class="summary-icon">{safe(icon)}</div>
        <div class="summary-content">
            <div class="metric-label">{safe(label)}</div>
            <div class="summary-value">{safe(value)}</div>
            <div class="metric-description">{safe(description)}</div>
        </div>
    </div>
    """


# Unified summary panel
def summary_panel(items):
    return f"""
    <div class="glass-card summary-panel">
        {''.join(items)}
    </div>
    """


# Empty-state component
def empty_state(icon, title, description):
    return f"""
    <div class="glass-card empty-state">
        <div class="empty-state-icon">{safe(icon)}</div>
        <h3>{safe(title)}</h3>
        <p>{safe(description)}</p>
    </div>
    """


# Responsive card grid
def card_grid(cards, columns=2):
    columns = max(1, min(int(columns), 6))

    return f"""
    <div class="card-grid" style="--columns:{columns};">
        {''.join(cards)}
    </div>
    """


# Split dashboard layout
def split_layout(left, right):
    return f"""
    <div class="split-layout">
        <div class="split-left">{left}</div>
        <div class="split-right">{right}</div>
    </div>
    """


# Horizontally scrollable row
def scrollable_row(cards):
    return f"""
    <div class="scrollable-row">
        {''.join(cards)}
    </div>
    """


# Render HTML
def render(content):
    st.html(content)