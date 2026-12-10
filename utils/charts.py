import pandas as pd
import plotly.graph_objects as go
import plotly.express as px


# Return colour based on US AQI category
def get_aqi_color(aqi):

    if pd.isna(aqi) or aqi < 0:
        return "#808080"

    if aqi <= 50:
        return "#22C55E"

    elif aqi <= 100:
        return "#EAB308"

    elif aqi <= 150:
        return "#F97316"

    elif aqi <= 200:
        return "#EF4444"

    elif aqi <= 300:
        return "#A855F7"

    else:
        return "#800026"


# Apply consistent glass theme to Plotly charts
def apply_chart_theme(fig):

    fig.update_layout(
        template="plotly_dark",

        paper_bgcolor="rgba(0, 0, 0, 0)",
        plot_bgcolor="rgba(0, 0, 0, 0)",

        font=dict(
            color="#DCEBF5",
            size=12
        ),

        title_font=dict(
            color="#F1F5F9",
            size=17
        ),

        hoverlabel=dict(
            bgcolor="#102433",
            bordercolor="#246078",
            font_color="#F1F5F9"
        ),

        margin=dict(
            l=45,
            r=25,
            t=65,
            b=45
        ),

        legend=dict(
            bgcolor="rgba(0, 0, 0, 0)"
        )
    )

    fig.update_xaxes(
        gridcolor="rgba(160, 210, 255, 0.08)",
        linecolor="rgba(160, 210, 255, 0.15)",
        zerolinecolor="rgba(160, 210, 255, 0.12)"
    )

    fig.update_yaxes(
        gridcolor="rgba(160, 210, 255, 0.08)",
        linecolor="rgba(160, 210, 255, 0.15)",
        zerolinecolor="rgba(160, 210, 255, 0.12)"
    )

    return fig


# Create numerical AQI gauge
def create_aqi_gauge(aqi):

    upper_limit = max(
        500,
        int(aqi)
    )

    tick_values = [
        0, 50, 100, 150,
        200, 300, 400, 500
    ]

    if upper_limit > 500:
        tick_values.append(upper_limit)

    fig = go.Figure(
        go.Indicator(

            mode="gauge+number",

            value=aqi,

            number=dict(
                font=dict(
                    size=65,
                    color=get_aqi_color(aqi)
                ),
                valueformat=".0f"
            ),

            title=dict(
                text="US Air Quality Index",
                font=dict(
                    size=20,
                    color="#F1F5F9"
                )
            ),

            gauge=dict(

                axis=dict(
                    range=[0, upper_limit],
                    tickmode="array",
                    tickvals=tick_values,

                    ticktext=[
                        str(value)
                        for value in tick_values
                    ],

                    tickfont=dict(
                        color="#C5D9E7",
                        size=12
                    ),

                    tickcolor="#94AFC4",
                    tickwidth=1,
                    ticklen=6,
                    ticks="outside"
                ),

                bar=dict(
                    color="#F1F5F9",
                    thickness=0.20
                ),

                bgcolor="rgba(0, 0, 0, 0)",

                borderwidth=0,

                steps=[
                    {
                        "range": [0, 50],
                        "color": "#22C55E"
                    },
                    {
                        "range": [50, 100],
                        "color": "#EAB308"
                    },
                    {
                        "range": [100, 150],
                        "color": "#F97316"
                    },
                    {
                        "range": [150, 200],
                        "color": "#EF4444"
                    },
                    {
                        "range": [200, 300],
                        "color": "#A855F7"
                    },
                    {
                        "range": [300, upper_limit],
                        "color": "#800026"
                    }
                ],

                threshold=dict(
                    line=dict(
                        color="#FFFFFF",
                        width=4
                    ),
                    thickness=0.85,
                    value=aqi
                )
            )
        )
    )

    fig = apply_chart_theme(fig)

    fig.update_layout(
        height=365,

        margin=dict(
            l=40,
            r=40,
            t=75,
            b=20
        )
    )

    return fig


# Create reusable line chart
def create_line_chart(
    df, x, y, title, ylabel, color
):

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

    fig.update_traces(
        line=dict(width=2.5),
        marker=dict(size=5)
    )

    return apply_chart_theme(fig)


# Create reusable bar chart
def create_bar_chart(
    df, x, y, title, ylabel, color
):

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

    fig.update_traces(
        marker_line_width=0,
        opacity=0.85
    )

    return apply_chart_theme(fig)