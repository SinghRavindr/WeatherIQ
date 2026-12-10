import pandas as pd
import plotly.graph_objects as go
import plotly.express as px


# US AQI category colours
def get_aqi_color(aqi):
    if pd.isna(aqi) or aqi < 0:
        return "#808080"

    for limit, color in [
        (50, "#22C55E"),
        (100, "#EAB308"),
        (150, "#F97316"),
        (200, "#EF4444"),
        (300, "#A855F7")
    ]:
        if aqi <= limit:
            return color

    return "#800026"


# Readable AQI text colour on dark backgrounds
def get_aqi_text_color(aqi):
    if pd.notna(aqi) and aqi > 300:
        return "#FB7185"

    return get_aqi_color(aqi)


# Shared transparent chart theme
def apply_chart_theme(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#DCEBF5", size=12),
        title_font=dict(color="#F1F5F9", size=17),
        margin=dict(l=45, r=25, t=60, b=45),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(
            bgcolor="#101820",
            bordercolor="#354A5C",
            font_color="#F1F5F9"
        )
    )

    axis_style = dict(
        gridcolor="rgba(215,235,255,0.08)",
        linecolor="rgba(215,235,255,0.15)",
        zerolinecolor="rgba(215,235,255,0.12)"
    )

    fig.update_xaxes(**axis_style)
    fig.update_yaxes(**axis_style)

    return fig


# Compact numerical AQI gauge
def create_aqi_gauge(aqi):
    upper_limit = max(500, aqi)
    ticks = [0, 50, 100, 150, 200, 300, 400, 500]

    if upper_limit > 500:
        ticks.append(upper_limit)

    ranges = [
        (0, 50, "#22C55E"),
        (50, 100, "#EAB308"),
        (100, 150, "#F97316"),
        (150, 200, "#EF4444"),
        (200, 300, "#A855F7"),
        (300, upper_limit, "#800026")
    ]

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=aqi,

        number=dict(
            font=dict(size=48, color=get_aqi_text_color(aqi)),
            valueformat=".0f"
        ),

        title=dict(
            text="US Air Quality Index",
            font=dict(size=17, color="#F1F5F9")
        ),

        gauge=dict(
            axis=dict(
                range=[0, upper_limit],
                tickmode="array",
                tickvals=ticks,
                tickfont=dict(size=10, color="#C5D9E7"),
                tickcolor="#94AFC4",
                ticks="outside",
                ticklen=5
            ),

            bar=dict(
                color="#F1F5F9",
                thickness=0.15
            ),

            bgcolor="rgba(0,0,0,0)",
            borderwidth=0,

            steps=[
                dict(range=[start, end], color=color)
                for start, end, color in ranges
            ],

            threshold=dict(
                line=dict(color="#FFFFFF", width=4),
                thickness=0.85,
                value=aqi
            )
        )
    ))

    apply_chart_theme(fig)

    fig.update_layout(
        height=245,
        margin=dict(l=35, r=35, t=50, b=15)
    )

    return fig


# Reusable line chart
def create_line_chart(df, x, y, title, ylabel, color):
    fig = px.line(
        df, x=x, y=y,
        title=title,
        markers=True,
        labels={x: x.capitalize(), y: ylabel},
        color_discrete_sequence=[color]
    )

    fig.update_traces(
        line=dict(width=2.5),
        marker=dict(size=5)
    )

    return apply_chart_theme(fig)


# Reusable bar chart
def create_bar_chart(df, x, y, title, ylabel, color):
    fig = px.bar(
        df, x=x, y=y,
        title=title,
        labels={x: x.capitalize(), y: ylabel},
        color_discrete_sequence=[color]
    )

    fig.update_traces(
        marker_line_width=0,
        opacity=0.85
    )

    return apply_chart_theme(fig)