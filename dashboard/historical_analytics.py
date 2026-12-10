import streamlit as st
import pandas as pd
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

from utils.charts import (
    create_line_chart,
    create_bar_chart,
    apply_chart_theme
)

from utils.exports import download_csv


# Format numerical values safely
def format_value(value, unit="", decimals=2):

    if pd.isna(value):
        return "N/A"

    return f"{value:,.{decimals}f}{unit}"


# Display historical analytics dashboard
def show_historical_analytics(location):

    st.header(
        f"{location['name']}, {location.get('country', '')}"
    )

    city_filename = (
        location["name"].lower().replace(" ", "_")
    )

    latest_date = date.today() - timedelta(days=7)

    # Historical date selection
    with st.container(border=True):

        st.subheader("Select Historical Period")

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
                value=min(
                    date(2025, 12, 31),
                    latest_date
                ),
                min_value=date(1940, 1, 1),
                max_value=latest_date
            )

        if st.button(
            "Load Historical Data",
            icon=":material/download:",
            use_container_width=True
        ):

            if start_date > end_date:

                st.error(
                    "Start date must not exceed end date."
                )

            else:

                try:

                    with st.spinner(
                        "Fetching historical weather data..."
                    ):

                        historical_data = cached_historical_data(
                            location["latitude"],
                            location["longitude"],
                            start_date.isoformat(),
                            end_date.isoformat()
                        )

                        historical_data = clean_data(
                            historical_data
                        )

                        if historical_data.empty:

                            st.warning(
                                "No historical data available."
                            )

                        else:

                            st.session_state[
                                "historical_data"
                            ] = historical_data

                            st.session_state[
                                "historical_range"
                            ] = (
                                start_date,
                                end_date
                            )

                            st.success(
                                "Historical data loaded successfully."
                            )

                except requests.exceptions.RequestException as e:

                    st.error(
                        f"Historical API Error: {e}"
                    )

    historical_data = st.session_state[
        "historical_data"
    ]

    # No historical dataset loaded
    if historical_data is None or historical_data.empty:

        st.html(
            """
            <div class="glass-card"
                 style="text-align:center; padding:40px;">

                <div style="font-size:60px;">
                    📊
                </div>

                <h3>Explore Historical Weather</h3>

                <p class="muted-text">
                    Select a date range and load historical
                    data to explore weather statistics,
                    trends and machine learning insights.
                </p>

            </div>
            """
        )

        return

    loaded_start, loaded_end = st.session_state[
        "historical_range"
    ]

    st.caption(
        f"Loaded period: {loaded_start} to {loaded_end}"
        f" | {len(historical_data):,} daily observations"
    )

    if (start_date, end_date) != (
        loaded_start,
        loaded_end
    ):

        st.info(
            "Click Load Historical Data to apply "
            "the selected date range."
        )

    # Calculate historical statistics
    stats = get_statistics(historical_data)

    monthly_data = get_monthly_trends(
        historical_data
    )

    yearly_data = get_yearly_trends(
        historical_data
    )

    monthly_data["month_name"] = (
        monthly_data["month"].apply(
            lambda x: calendar.month_abbr[int(x)]
        )
    )

    # Statistical summary
    st.subheader("Weather Statistics")

    metrics = [
        (
            "🌡️",
            "Average Temperature",
            format_value(
                stats["average_temperature"],
                "°C"
            )
        ),
        (
            "☀️",
            "Maximum Temperature",
            format_value(
                stats["maximum_temperature"],
                "°C"
            )
        ),
        (
            "❄️",
            "Minimum Temperature",
            format_value(
                stats["minimum_temperature"],
                "°C"
            )
        ),
        (
            "💧",
            "Average Humidity",
            format_value(
                stats["average_humidity"],
                "%"
            )
        ),
        (
            "🌧️",
            "Total Precipitation",
            format_value(
                stats["total_rainfall"],
                " mm",
                1
            )
        ),
        (
            "🌬️",
            "Average Daily Max Wind",
            format_value(
                historical_data[
                    "wind_speed_10m_max"
                ].mean(),
                " km/h"
            )
        )
    ]

    # Display transparent statistic cards
    for start in range(0, len(metrics), 3):

        columns = st.columns(3)

        for column, metric in zip(
            columns,
            metrics[start:start + 3]
        ):

            icon, label, value = metric

            with column:

                st.html(
                    f"""
                    <div class="glass-card" style="
                        padding:22px;
                        min-height:145px;
                    ">

                        <div style="font-size:28px;">
                            {icon}
                        </div>

                        <div class="muted-text"
                             style="margin-top:8px;">
                            {label}
                        </div>

                        <div style="
                            font-size:clamp(22px, 2vw, 30px);
                            font-weight:700;
                            color:#F1F5F9;
                            margin-top:8px;
                            overflow-wrap:anywhere;
                        ">
                            {value}
                        </div>

                    </div>
                    """
                )

    st.caption(
        "Temperature standard deviation: "
        f"{format_value(stats['temperature_std'], '°C')}"
    )

    st.write("")

    # Historical analytics sections
    daily_tab, monthly_tab, yearly_tab, data_tab = st.tabs([
        "Daily Trends",
        "Monthly Trends",
        "Yearly Trends",
        "Datasets & Exports"
    ])


    # DAILY WEATHER TRENDS
    with daily_tab:

        st.subheader("Historical Daily Temperature")

        fig = px.line(
            historical_data,
            x="time",
            y="temperature_2m_mean",

            title="Daily Mean Temperature",

            labels={
                "time": "Date",
                "temperature_2m_mean": "Temperature (°C)"
            },

            color_discrete_sequence=["#00D9FF"]
        )

        fig.update_traces(
            line=dict(width=1.5)
        )

        fig = apply_chart_theme(fig)

        fig.update_xaxes(
            rangeslider_visible=True
        )

        fig.update_layout(height=420)

        st.plotly_chart(
            fig,
            theme=None
        )


    # MONTHLY WEATHER TRENDS
    with monthly_tab:

        st.subheader("Monthly Weather Trends")

        st.caption(
            "Observations are grouped by calendar month "
            "across the loaded historical period."
        )

        fig = go.Figure()

        temperature_series = [
            (
                "minimum_temperature",
                "Minimum Temperature",
                "#8B7CFF"
            ),
            (
                "maximum_temperature",
                "Maximum Temperature",
                "#FB923C"
            ),
            (
                "average_temperature",
                "Average Temperature",
                "#00D9FF"
            )
        ]

        for column, name, color in temperature_series:

            fig.add_trace(
                go.Scatter(
                    x=monthly_data["month_name"],
                    y=monthly_data[column],

                    mode="lines+markers",

                    name=name,

                    line=dict(
                        color=color,
                        width=2.5
                    ),

                    marker=dict(size=7),

                    fill=(
                        "tonexty"
                        if column == "maximum_temperature"
                        else None
                    ),

                    fillcolor="rgba(100,160,230,0.08)"
                )
            )

        fig = apply_chart_theme(fig)

        fig.update_layout(
            title="Monthly Temperature Trends",
            xaxis_title="Month",
            yaxis_title="Temperature (°C)",
            hovermode="x unified",
            height=380
        )

        st.plotly_chart(
            fig,
            theme=None
        )

        col1, col2 = st.columns(2)

        with col1:

            fig = create_line_chart(
                monthly_data,
                "month_name",
                "average_humidity",
                "Monthly Average Humidity",
                "Humidity (%)",
                "#38BDF8"
            )

            fig.update_yaxes(range=[0, 100])

            fig.update_layout(
                height=340,
                xaxis_title="Month"
            )

            st.plotly_chart(
                fig,
                theme=None
            )

        with col2:

            fig = create_bar_chart(
                monthly_data,
                "month_name",
                "average_daily_rainfall",
                "Monthly Average Daily Precipitation",
                "Precipitation (mm/day)",
                "#00D9FF"
            )

            fig.update_layout(
                height=340,
                xaxis_title="Month"
            )

            st.plotly_chart(
                fig,
                theme=None
            )


    # YEARLY WEATHER TRENDS
    with yearly_tab:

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
                "#FB923C"
            )

            fig.update_xaxes(dtick=1)

            fig.update_layout(height=340)

            st.plotly_chart(
                fig,
                theme=None
            )

        with col2:

            fig = create_bar_chart(
                yearly_data,
                "year",
                "total_rainfall",
                "Yearly Total Precipitation",
                "Precipitation (mm)",
                "#38BDF8"
            )

            fig.update_xaxes(dtick=1)

            fig.update_layout(height=340)

            st.plotly_chart(
                fig,
                theme=None
            )

        fig = create_line_chart(
            yearly_data,
            "year",
            "average_humidity",
            "Yearly Average Humidity",
            "Humidity (%)",
            "#34D399"
        )

        fig.update_xaxes(dtick=1)

        fig.update_yaxes(range=[0, 100])

        fig.update_layout(height=330)

        st.plotly_chart(
            fig,
            theme=None
        )


    # DATASETS AND CSV EXPORTS
    with data_tab:

        st.subheader("Historical Weather Datasets")

        with st.expander(
            "View Daily Historical Data"
        ):

            st.dataframe(
                historical_data,
                hide_index=True
            )

        with st.expander(
            "View Monthly Trends"
        ):

            st.dataframe(
                monthly_data,
                hide_index=True
            )

        with st.expander(
            "View Yearly Trends"
        ):

            st.dataframe(
                yearly_data,
                hide_index=True
            )

        st.subheader("Download Weather Datasets")

        col1, col2, col3 = st.columns(3)

        with col1:

            download_csv(
                historical_data,
                f"{city_filename}_historical_weather_"
                f"{loaded_start}_{loaded_end}.csv",
                "Download Historical Data"
            )

        with col2:

            download_csv(
                monthly_data,
                f"{city_filename}_monthly_trends_"
                f"{loaded_start}_{loaded_end}.csv",
                "Download Monthly Trends"
            )

        with col3:

            download_csv(
                yearly_data,
                f"{city_filename}_yearly_trends_"
                f"{loaded_start}_{loaded_end}.csv",
                "Download Yearly Trends"
            )