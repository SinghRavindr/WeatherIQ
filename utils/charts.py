import pandas as pd
import plotly.graph_objects as go
import plotly.express as px


# Create AQI gauge
def create_aqi_gauge(aqi):

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=aqi,
            title={"text": "US Air Quality Index"},

            gauge={
                "axis": {"range": [0, max(500, aqi)]},
                "bar": {"color": "#333333"},

                "steps": [
                    {"range": [0, 50], "color": "#00a650"},
                    {"range": [50, 100], "color": "#e5c300"},
                    {"range": [100, 150], "color": "#ee861b"},
                    {"range": [150, 200], "color": "#dc3030"},
                    {"range": [200, 300], "color": "#9247b0"},
                    {"range": [300, max(500, aqi)], "color": "#800026"}
                ]
            }
        )
    )

    fig.update_layout(
        height=350,
        margin=dict(l=30, r=30, t=60, b=30)
    )

    return fig


# Reusable line chart
def create_line_chart(df, x, y, title, ylabel, color):

    fig = px.line(
        df,
        x=x,
        y=y,
        title=title,
        markers=True,
        labels={
            x: x.capitalize(),
            y: ylabel
        },
        color_discrete_sequence=[color]
    )

    return fig


# Reusable bar chart
def create_bar_chart(df, x, y, title, ylabel, color):

    fig = px.bar(
        df,
        x=x,
        y=y,
        title=title,
        labels={
            x: x.capitalize(),
            y: ylabel
        },
        color_discrete_sequence=[color]
    )

    return fig


# Return color according to AQI category
def get_aqi_color(aqi):

    if pd.isna(aqi) or aqi < 0:
        return "#808080"

    elif aqi <= 50:
        return "#00a650"

    elif aqi <= 100:
        return "#e5c300"

    elif aqi <= 150:
        return "#ee861b"

    elif aqi <= 200:
        return "#dc3030"

    elif aqi <= 300:
        return "#9247b0"

    else:
        return "#800026"