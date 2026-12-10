import streamlit as st
import pandas as pd
import requests
import calendar
import plotly.graph_objects as go
import plotly.express as px

from datetime import date, timedelta

from utils.cache import cached_historical_data
from utils.formatting import (
    format_value, get_city_filename, get_location_name
)
from utils.components import (
    horizontal_card, card_grid, empty_state, render
)
from utils.charts import (
    create_line_chart, create_bar_chart, apply_chart_theme
)
from utils.exports import download_csv

from analytics import (
    clean_data, get_statistics,
    get_monthly_trends, get_yearly_trends
)


# Historical date selection and data loading
def load_historical_period(location):
    latest_date = date.today() - timedelta(days=7)

    loaded_range = st.session_state.get("historical_range")

    default_start, default_end = loaded_range or (
        date(2020, 1, 1),
        min(date(2025, 12, 31), latest_date)
    )

    with st.container(border=True):

        col1, col2, col3 = st.columns([1, 1, 1])

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=default_start,
                min_value=date(1940, 1, 1),
                max_value=latest_date
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=default_end,
                min_value=date(1940, 1, 1),
                max_value=latest_date
            )

        with col3:
            st.write("")
            st.write("")

            load_clicked = st.button(
                "Load Historical Data",
                icon=":material/download:",
                use_container_width=True
            )

        if load_clicked:

            if start_date > end_date:
                st.error("Start date must not exceed end date.")

            else:
                try:
                    with st.spinner("Fetching historical data..."):

                        data = cached_historical_data(
                            location["latitude"],
                            location["longitude"],
                            start_date.isoformat(),
                            end_date.isoformat()
                        )

                        data = clean_data(data)

                        if data.empty:
                            st.warning("No historical data available.")

                        else:
                            st.session_state["historical_data"] = data
                            st.session_state["historical_range"] = (
                                start_date, end_date
                            )

                            st.success("Historical data loaded.")

                except requests.exceptions.RequestException as e:
                    st.error(f"Historical API Error: {e}")

    return start_date, end_date


# Compact historical statistic cards
def show_statistics(data):

    stats = get_statistics(data)

    metrics = [
        ("🌡️", "Average Temperature",
         stats["average_temperature"], "°C"),

        ("☀️", "Maximum Temperature",
         stats["maximum_temperature"], "°C"),

        ("❄️", "Minimum Temperature",
         stats["minimum_temperature"], "°C"),

        ("💧", "Average Humidity",
         stats["average_humidity"], "%"),

        ("🌧️", "Total Precipitation",
         stats["total_rainfall"], " mm"),

        ("🌬️", "Average Daily Max Wind",
         data["wind_speed_10m_max"].mean(), " km/h")
    ]

    cards = [
        horizontal_card(
            icon, label,
            format_value(value, unit, 1, thousands=True)
        )
        for icon, label, value, unit in metrics
    ]

    render(f"""
        <div class="historical-statistics">
            {card_grid(cards, columns=3)}
        </div>
    """)

    st.caption(
        "Temperature standard deviation: "
        + format_value(stats["temperature_std"], "°C", 2)
    )


# Daily temperature analysis
def show_daily_trends(data):

    fig = px.line(
        data,
        x="time",
        y="temperature_2m_mean",
        title="Daily Mean Temperature",
        labels={
            "time": "Date",
            "temperature_2m_mean": "Temperature (°C)"
        },
        color_discrete_sequence=["#00D9FF"]
    )

    fig.update_traces(line=dict(width=1.5))

    apply_chart_theme(fig)

    fig.update_xaxes(rangeslider_visible=True)
    fig.update_layout(height=420)

    st.plotly_chart(fig, theme=None)


# Monthly temperature, humidity and precipitation
def show_monthly_trends(data):

    st.caption(
        "Observations are grouped by calendar month "
        "across the loaded historical period."
    )

    fig = go.Figure()

    temperature_series = [
        ("minimum_temperature", "Minimum Temperature", "#8B7CFF"),
        ("maximum_temperature", "Maximum Temperature", "#FB923C"),
        ("average_temperature", "Average Temperature", "#00D9FF")
    ]

    for field, name, color in temperature_series:

        fig.add_trace(go.Scatter(
            x=data["month_name"],
            y=data[field],
            mode="lines+markers",
            name=name,
            line=dict(color=color, width=2.5),
            marker=dict(size=6),
            fill="tonexty" if field == "maximum_temperature" else None,
            fillcolor="rgba(100,160,230,0.08)"
        ))

    apply_chart_theme(fig)

    fig.update_layout(
        title="Monthly Temperature Trends",
        xaxis_title="Month",
        yaxis_title="Temperature (°C)",
        hovermode="x unified",
        height=380
    )

    st.plotly_chart(fig, theme=None)

    charts = [
        (
            create_line_chart,
            "average_humidity",
            "Monthly Average Humidity",
            "Humidity (%)",
            "#38BDF8"
        ),
        (
            create_bar_chart,
            "average_daily_rainfall",
            "Monthly Average Daily Precipitation",
            "Precipitation (mm/day)",
            "#00D9FF"
        )
    ]

    for column, chart in zip(st.columns(2), charts):

        chart_function, field, title, ylabel, color = chart

        with column:

            fig = chart_function(
                data, "month_name", field, title, ylabel, color
            )

            if field == "average_humidity":
                fig.update_yaxes(range=[0, 100])

            fig.update_layout(height=340, xaxis_title="Month")

            st.plotly_chart(fig, theme=None)


# Yearly weather trends
def show_yearly_trends(data):

    st.caption(
        "Yearly totals cover only the selected date range."
    )

    charts = [
        (
            create_line_chart,
            "average_temperature",
            "Yearly Average Temperature",
            "Temperature (°C)",
            "#FB923C"
        ),
        (
            create_bar_chart,
            "total_rainfall",
            "Yearly Total Precipitation",
            "Precipitation (mm)",
            "#38BDF8"
        )
    ]

    for column, chart in zip(st.columns(2), charts):

        chart_function, field, title, ylabel, color = chart

        with column:

            fig = chart_function(
                data, "year", field, title, ylabel, color
            )

            fig.update_xaxes(dtick=1)
            fig.update_layout(height=340)

            st.plotly_chart(fig, theme=None)

    fig = create_line_chart(
        data, "year", "average_humidity",
        "Yearly Average Humidity", "Humidity (%)", "#34D399"
    )

    fig.update_xaxes(dtick=1)
    fig.update_yaxes(range=[0, 100])
    fig.update_layout(height=330)

    st.plotly_chart(fig, theme=None)


# Historical datasets and CSV exports
def show_data_exports(daily, monthly, yearly, filename, loaded_range):

    start, end = loaded_range

    datasets = [
        ("Daily Historical Data", daily, "historical_weather"),
        ("Monthly Trends", monthly, "monthly_trends"),
        ("Yearly Trends", yearly, "yearly_trends")
    ]

    st.subheader("Historical Weather Datasets")

    for title, data, suffix in datasets:

        with st.expander(f"View {title}"):
            st.dataframe(data, hide_index=True)

    st.subheader("Download Weather Datasets")

    for column, dataset in zip(st.columns(3), datasets):

        title, data, suffix = dataset

        with column:
            download_csv(
                data,
                f"{filename}_{suffix}_{start}_{end}.csv",
                f"Download {title}"
            )


# Main historical analytics dashboard
def show_historical_analytics(location):

    st.header(get_location_name(location))

    selected_range = load_historical_period(location)

    data = st.session_state.get("historical_data")

    if data is None or data.empty:
        render(empty_state(
            "📊",
            "Explore Historical Weather",
            "Select a date range and load historical weather "
            "data to explore statistics, trends and ML insights."
        ))
        return

    loaded_range = st.session_state["historical_range"]
    loaded_start, loaded_end = loaded_range

    st.caption(
        f"Loaded period: {loaded_start} to {loaded_end}"
        f" | {len(data):,} daily observations"
    )

    if selected_range != loaded_range:
        st.info(
            "Click Load Historical Data to apply the selected range."
        )

    # Prepare monthly and yearly datasets
    monthly = get_monthly_trends(data)
    yearly = get_yearly_trends(data)

    monthly["month_name"] = monthly["month"].apply(
        lambda month: calendar.month_abbr[int(month)]
    )

    # Compact statistic cards
    show_statistics(data)

    # Internal analytics tabs
    daily_tab, monthly_tab, yearly_tab, export_tab = st.tabs([
        "Daily Trends",
        "Monthly Trends",
        "Yearly Trends",
        "Datasets & Exports"
    ])

    with daily_tab:
        show_daily_trends(data)

    with monthly_tab:
        show_monthly_trends(monthly)

    with yearly_tab:
        show_yearly_trends(yearly)

    with export_tab:
        show_data_exports(
            data, monthly, yearly,
            get_city_filename(location["name"]),
            loaded_range
        )