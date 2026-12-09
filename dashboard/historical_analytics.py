import streamlit as st
import requests
import calendar
import plotly.graph_objects as go
import plotly.express as px

from datetime import date, timedelta

from utils.cache import cached_historical_data

from analytics import (
    clean_data,
    get_statistics,
    get_monthly_trends,
    get_yearly_trends
)

from utils.charts import create_line_chart, create_bar_chart
from utils.exports import download_csv


def show_historical_analytics(location):

    st.header(
        f"{location['name']}, {location.get('country', '')}"
    )

    st.subheader("Historical Weather Analytics")

    city_filename = location["name"].lower().replace(" ", "_")

    latest_date = date.today() - timedelta(days=7)

    # Date selection
    col1, col2 = st.columns(2)

    with col1:

        start_date = st.date_input(
            "Start Date",
            value=date(2020, 1, 1),
            min_value=date(1940, 1, 1),
            max_value=latest_date
        )

    with col2:

        end_date = st.date_input(
            "End Date",
            value=min(date(2025, 12, 31), latest_date),
            min_value=date(1940, 1, 1),
            max_value=latest_date
        )

    # Fetch historical data
    if st.button("Load Historical Data"):

        if start_date > end_date:
            st.error("Start date must not exceed end date.")

        else:
            try:
                with st.spinner("Fetching historical weather data..."):

                    historical_data = cached_historical_data(
                        location["latitude"],
                        location["longitude"],
                        start_date.isoformat(),
                        end_date.isoformat()
                    )

                    historical_data = clean_data(historical_data)

                    if historical_data.empty:
                        st.warning("No historical data available.")

                    else:
                        st.session_state["historical_data"] = historical_data

                        st.session_state["historical_range"] = (
                            start_date,
                            end_date
                        )

                        st.success("Historical data loaded.")

            except requests.exceptions.RequestException as e:
                st.error(f"Historical API Error: {e}")

    # Retrieve stored historical data
    historical_data = st.session_state["historical_data"]

    if historical_data is None or historical_data.empty:
        return

    loaded_start, loaded_end = st.session_state[
        "historical_range"
    ]

    st.caption(
        f"Loaded data: {loaded_start} to {loaded_end}"
    )

    if (start_date, end_date) != (loaded_start, loaded_end):
        st.info("Click Load Historical Data to apply the new dates.")

    # Calculate statistics and trends
    stats = get_statistics(historical_data)

    monthly_data = get_monthly_trends(historical_data)

    yearly_data = get_yearly_trends(historical_data)

    # Historical statistics
    st.subheader("Weather Statistics")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average Temperature",
        f"{stats['average_temperature']:.2f} °C"
    )

    col2.metric(
        "Maximum Temperature",
        f"{stats['maximum_temperature']:.2f} °C"
    )

    col3.metric(
        "Minimum Temperature",
        f"{stats['minimum_temperature']:.2f} °C"
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Average Humidity",
        f"{stats['average_humidity']:.2f} %"
    )

    col5.metric(
        "Total Precipitation",
        f"{stats['total_rainfall']:.2f} mm"
    )

    col6.metric(
        "Temperature Std. Dev.",
        f"{stats['temperature_std']:.2f} °C"
    )

    st.metric(
        "Average Daily Maximum Wind Speed",
        f"{historical_data['wind_speed_10m_max'].mean():.2f} km/h"
    )

    # Historical daily temperature
    st.subheader("Historical Daily Temperature")

    fig = px.line(
        historical_data,
        x="time",
        y="temperature_2m_mean",
        title="Daily Mean Temperature",
        labels={
            "time": "Date",
            "temperature_2m_mean": "Temperature (°C)"
        }
    )

    fig.update_xaxes(rangeslider_visible=True)

    st.plotly_chart(fig)

    # Convert month numbers into names
    monthly_data["month_name"] = monthly_data[
        "month"
    ].apply(lambda x: calendar.month_abbr[int(x)])

    # Monthly weather trends
    st.subheader("Monthly Weather Trends")

    fig = go.Figure()

    temperature_series = [
        ("maximum_temperature", "Maximum", "#ef4444"),
        ("average_temperature", "Average", "#10b981"),
        ("minimum_temperature", "Minimum", "#3b82f6")
    ]

    for column, name, color in temperature_series:

        fig.add_trace(
            go.Scatter(
                x=monthly_data["month_name"],
                y=monthly_data[column],
                mode="lines+markers",
                name=name,
                line=dict(color=color)
            )
        )

    fig.update_layout(
        title="Monthly Temperature Trends",
        xaxis_title="Month",
        yaxis_title="Temperature (°C)",
        hovermode="x unified"
    )

    st.plotly_chart(fig)

    # Monthly humidity and precipitation
    col1, col2 = st.columns(2)

    with col1:

        fig = create_line_chart(
            monthly_data,
            "month_name",
            "average_humidity",
            "Monthly Average Humidity",
            "Humidity (%)",
            "#3b82f6"
        )

        fig.update_yaxes(range=[0, 100])
        st.plotly_chart(fig)

    with col2:

        fig = create_bar_chart(
            monthly_data,
            "month_name",
            "average_daily_rainfall",
            "Monthly Average Daily Precipitation",
            "Precipitation (mm/day)",
            "#06b6d4"
        )

        st.plotly_chart(fig)

    # Yearly weather trends
    st.subheader("Yearly Weather Trends")

    st.caption(
        "Yearly totals cover only the selected date range."
    )

    col1, col2 = st.columns(2)

    with col1:

        fig = create_line_chart(
            yearly_data,
            "year",
            "average_temperature",
            "Yearly Average Temperature",
            "Temperature (°C)",
            "#ef4444"
        )

        fig.update_xaxes(dtick=1)
        st.plotly_chart(fig)

    with col2:

        fig = create_bar_chart(
            yearly_data,
            "year",
            "total_rainfall",
            "Yearly Total Precipitation",
            "Precipitation (mm)",
            "#3b82f6"
        )

        fig.update_xaxes(dtick=1)
        st.plotly_chart(fig)

    # Yearly humidity
    fig = create_line_chart(
        yearly_data,
        "year",
        "average_humidity",
        "Yearly Average Humidity",
        "Humidity (%)",
        "#10b981"
    )

    fig.update_xaxes(dtick=1)
    fig.update_yaxes(range=[0, 100])

    st.plotly_chart(fig)

    # Raw data tables
    with st.expander("View Historical Weather Data"):
        st.dataframe(historical_data, hide_index=True)

    with st.expander("View Monthly Trends"):
        st.dataframe(monthly_data, hide_index=True)

    with st.expander("View Yearly Trends"):
        st.dataframe(yearly_data, hide_index=True)

    # Download historical datasets
    st.subheader("Download Weather Datasets")

    col1, col2, col3 = st.columns(3)

    with col1:

        download_csv(
            historical_data,
            f"{city_filename}_historical_weather_{loaded_start}_{loaded_end}.csv",
            "Download Historical Data"
        )

    with col2:

        download_csv(
            monthly_data,
            f"{city_filename}_monthly_trends_{loaded_start}_{loaded_end}.csv",
            "Download Monthly Trends"
        )

    with col3:

        download_csv(
            yearly_data,
            f"{city_filename}_yearly_trends_{loaded_start}_{loaded_end}.csv",
            "Download Yearly Trends"
        )