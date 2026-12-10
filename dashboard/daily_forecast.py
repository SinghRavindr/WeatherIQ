import streamlit as st
import plotly.graph_objects as go

from utils.weather_icons import get_weather_condition
from utils.formatting import format_value, get_city_filename, get_location_name
from utils.components import (
    forecast_card, scrollable_row, summary_item,
    summary_panel, empty_state, render
)
from utils.charts import create_line_chart, create_bar_chart, apply_chart_theme
from utils.exports import download_csv


# Find the day containing a maximum or minimum value
def get_weekly_insight(data, field, icon, label, unit, maximum=True):
    valid_values = data[field].dropna()

    if valid_values.empty:
        return summary_item(icon, label, "N/A")

    index = (
        valid_values.idxmax()
        if maximum else valid_values.idxmin()
    )

    row = data.loc[index]

    return summary_item(
        icon,
        label,
        format_value(row[field], unit, 0),
        row["time"].strftime("%A, %d %b")
    )


# Display seven-day forecast
def show_daily_forecast(location, daily_data):
    st.header(get_location_name(location))

    if daily_data is None or daily_data.empty:
        render(empty_state(
            "📅", "Daily Forecast Unavailable",
            "No daily weather data is currently available."
        ))
        return

    city_filename = get_city_filename(location["name"])

    # Weekly forecast cards
    st.subheader("Weekly Weather Outlook")

    cards = []

    for i, (_, row) in enumerate(daily_data.iterrows()):
        condition, emoji = get_weather_condition(
            row.get("weather_code")
        )

        cards.append(forecast_card(
            title=row["time"].strftime("%A"),
            date=row["time"].strftime("%d %b"),
            emoji=emoji,
            condition=condition,
            temperature=format_value(row["temperature_2m_max"], "°C", 0),
            minimum=format_value(row["temperature_2m_min"], "°C", 0),
            rain=format_value(row["precipitation_probability_max"], "%", 0),
            uv=format_value(row["uv_index_max"]),
            active=(i == 0)
        ))

    render(scrollable_row(cards))

    # Unified weekly summary panel
    st.subheader("Weekly Weather Summary")

    insights = [
        get_weekly_insight(
            daily_data, "temperature_2m_max",
            "☀️", "Warmest Day", "°C"
        ),
        get_weekly_insight(
            daily_data, "temperature_2m_min",
            "❄️", "Coldest Day", "°C", maximum=False
        ),
        get_weekly_insight(
            daily_data, "precipitation_probability_max",
            "🌧️", "Maximum Rain Chance", "%"
        )
    ]

    render(summary_panel(insights))

    # Weekly temperature trends
    st.subheader("Weekly Temperature Trends")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=daily_data["time"],
        y=daily_data["temperature_2m_min"],
        mode="lines+markers",
        name="Minimum Temperature",
        line=dict(color="#00D9FF", width=2.5),
        marker=dict(size=7)
    ))

    fig.add_trace(go.Scatter(
        x=daily_data["time"],
        y=daily_data["temperature_2m_max"],
        mode="lines+markers",
        name="Maximum Temperature",
        line=dict(color="#FB923C", width=2.5),
        marker=dict(size=7),
        fill="tonexty",
        fillcolor="rgba(100,160,230,0.10)"
    ))

    apply_chart_theme(fig)

    fig.update_layout(
        title="Daily Maximum and Minimum Temperature",
        xaxis_title="Date",
        yaxis_title="Temperature (°C)",
        hovermode="x unified",
        height=370
    )

    fig.update_xaxes(tickformat="%a, %d %b")
    st.plotly_chart(fig, theme=None)

    # Daily precipitation charts
    charts = [
        (
            "precipitation_sum",
            "Daily Precipitation",
            "Precipitation (mm)",
            "#38BDF8"
        ),
        (
            "precipitation_probability_max",
            "Maximum Precipitation Probability",
            "Probability (%)",
            "#00D9FF"
        )
    ]

    for column, chart in zip(st.columns(2), charts):
        field, title, ylabel, color = chart

        with column:
            fig = create_bar_chart(
                daily_data, "time", field, title, ylabel, color
            )

            if field == "precipitation_probability_max":
                fig.update_yaxes(range=[0, 100])

            fig.update_xaxes(tickformat="%a, %d %b")
            fig.update_layout(height=330)

            st.plotly_chart(fig, theme=None)

    # Daily maximum wind speed
    fig = create_line_chart(
        daily_data, "time", "wind_speed_10m_max",
        "Daily Maximum Wind Speed", "Wind Speed (km/h)", "#34D399"
    )

    fig.update_xaxes(tickformat="%a, %d %b")
    fig.update_layout(height=320)

    st.plotly_chart(fig, theme=None)

    # Sunrise and sunset table
    st.subheader("🌅 Sunrise and Sunset")

    sunlight_data = daily_data[
        ["time", "sunrise", "sunset"]
    ].copy()

    sunlight_data["time"] = sunlight_data["time"].dt.strftime(
        "%A, %d %b %Y"
    )

    for field in ["sunrise", "sunset"]:
        sunlight_data[field] = sunlight_data[field].dt.strftime(
            "%I:%M %p"
        )

    sunlight_data.rename(columns={
        "time": "Date",
        "sunrise": "🌅 Sunrise",
        "sunset": "🌇 Sunset"
    }, inplace=True)

    st.dataframe(sunlight_data, hide_index=True)

    # Raw data and CSV export
    with st.expander("View Daily Forecast Data"):
        st.dataframe(daily_data, hide_index=True)

    download_csv(
        daily_data,
        f"{city_filename}_daily_forecast.csv",
        "Download Daily Forecast CSV"
    )