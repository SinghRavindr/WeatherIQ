import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from utils.weather_icons import get_weather_condition
from utils.formatting import format_value, get_city_filename, get_location_name
from utils.components import forecast_card, scrollable_row, empty_state, render
from utils.charts import create_line_chart, create_bar_chart, apply_chart_theme
from utils.exports import download_csv


# Display hourly forecast dashboard
def show_hourly_forecast(location, hourly_data):
    st.header(get_location_name(location))

    if hourly_data is None or hourly_data.empty:
        render(empty_state(
            "🕒", "Hourly Forecast Unavailable",
            "No hourly weather data is currently available."
        ))
        return

    city_filename = get_city_filename(location["name"])

    # Hourly summary statistics
    minimum = hourly_data["temperature_2m"].min()
    maximum = hourly_data["temperature_2m"].max()

    temperature_range = (
        f"{minimum:.0f}°–{maximum:.0f}°C"
        if pd.notna(minimum) and pd.notna(maximum)
        else "N/A"
    )

    metrics = [
        ("🌡️ Temperature Range", temperature_range),
        ("🌧️ Maximum Rain Chance", format_value(
            hourly_data["precipitation_probability"].max(), "%", 0
        )),
        ("💧 Average Humidity", format_value(
            hourly_data["relative_humidity_2m"].mean(), "%", 0
        )),
        ("🌬️ Maximum Wind Speed", format_value(
            hourly_data["wind_speed_10m"].max(), " km/h"
        ))
    ]

    for column, (label, value) in zip(st.columns(4), metrics):
        column.metric(label, value)

    # Hourly forecast cards
    st.subheader("Upcoming 24 Hours")

    cards = []

    for i, (_, row) in enumerate(hourly_data.iterrows()):
        condition, emoji = get_weather_condition(
            row.get("weather_code"), row.get("is_day", 1)
        )

        cards.append(forecast_card(
            title=row["time"].strftime("%I %p").lstrip("0"),
            emoji=emoji,
            condition=condition,
            temperature=format_value(row["temperature_2m"], "°C", 0),
            rain=format_value(row["precipitation_probability"], "%", 0),
            active=(i == 0)
        ))

    render(scrollable_row(cards))
    st.caption("Scroll horizontally to explore all 24 hours.")

    # Temperature and feels-like comparison
    st.subheader("Hourly Temperature Trends")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=hourly_data["time"],
        y=hourly_data["temperature_2m"],
        mode="lines+markers",
        name="Temperature",
        line=dict(color="#00D9FF", width=3),
        marker=dict(size=5),
        fill="tozeroy",
        fillcolor="rgba(0,217,255,0.08)"
    ))

    if "apparent_temperature" in hourly_data.columns:
        fig.add_trace(go.Scatter(
            x=hourly_data["time"],
            y=hourly_data["apparent_temperature"],
            mode="lines",
            name="Feels Like",
            line=dict(color="#8B7CFF", width=2.5, dash="dot")
        ))

    apply_chart_theme(fig)

    fig.update_layout(
        title="Temperature and Feels-Like Temperature",
        xaxis_title="Time",
        yaxis_title="Temperature (°C)",
        hovermode="x unified",
        height=370
    )

    fig.update_xaxes(tickformat="%I %p")
    st.plotly_chart(fig, theme=None)

    # Humidity and precipitation charts
    charts = [
        (
            create_line_chart,
            "relative_humidity_2m",
            "Hourly Humidity",
            "Humidity (%)",
            "#38BDF8"
        ),
        (
            create_bar_chart,
            "precipitation_probability",
            "Precipitation Probability",
            "Probability (%)",
            "#00D9FF"
        )
    ]

    for column, chart in zip(st.columns(2), charts):
        chart_function, field, title, ylabel, color = chart

        with column:
            fig = chart_function(
                hourly_data, "time", field, title, ylabel, color
            )

            fig.update_yaxes(range=[0, 100])
            fig.update_xaxes(tickformat="%I %p")
            fig.update_layout(height=330)

            st.plotly_chart(fig, theme=None)

    # Wind speed chart
    fig = create_line_chart(
        hourly_data, "time", "wind_speed_10m",
        "Hourly Wind Speed", "Wind Speed (km/h)", "#34D399"
    )

    fig.update_xaxes(tickformat="%I %p")
    fig.update_layout(height=320)

    st.plotly_chart(fig, theme=None)

    # Raw data and CSV export
    with st.expander("View Hourly Forecast Data"):
        st.dataframe(hourly_data, hide_index=True)

    download_csv(
        hourly_data,
        f"{city_filename}_hourly_forecast.csv",
        "Download Hourly Forecast CSV"
    )