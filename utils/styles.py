import streamlit as st


def apply_global_styles():

    st.markdown(
        """
        <style>

        /* Global design variables */

        :root {
            --background: #03080E;
            --cyan: #00D9FF;
            --purple: #8B7CFF;
            --text: #F1F5F9;
            --muted: #94AFC4;

            --glass: rgba(160, 210, 255, 0.05);
            --border: rgba(160, 220, 255, 0.17);
            --radius: 18px;

            --glass-gradient: linear-gradient(
                135deg,
                rgba(160, 210, 255, 0.10),
                rgba(80, 140, 190, 0.025)
            );
        }


        /* Application background */

        .stApp {

            background:
                radial-gradient(
                    ellipse at 85% 5%,
                    rgba(0, 150, 200, 0.20),
                    transparent 45%
                ),
                radial-gradient(
                    ellipse at 10% 85%,
                    rgba(90, 55, 180, 0.15),
                    transparent 45%
                ),
                radial-gradient(
                    ellipse at 70% 95%,
                    rgba(0, 110, 150, 0.10),
                    transparent 40%
                ),
                #03080E;

            background-attachment: fixed;

            color: var(--text);
        }

        [data-testid="stMain"] {
            background: transparent;
        }

        .block-container {

            padding-top: 2rem;
            padding-bottom: 2.5rem;
            max-width: 1600px;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }


        /* Sidebar */

        [data-testid="stSidebar"] {

            background: linear-gradient(
                160deg,
                rgba(20, 48, 66, 0.45),
                rgba(5, 12, 25, 0.70)
            );

            backdrop-filter: blur(28px);
            -webkit-backdrop-filter: blur(28px);

            border-right: 1px solid var(--border);
        }

        .brand {

            font-size: 29px;
            font-weight: 750;
            letter-spacing: -1px;
            color: #FFFFFF;
        }

        .brand-accent {
            color: var(--cyan);
        }

        .brand-description {

            font-size: 12px;
            color: var(--muted);
            margin-top: 5px;
            margin-bottom: 25px;
        }

        .navigation-label {

            color: var(--muted);
            font-size: 11px;
            letter-spacing: 2px;
            font-weight: 600;
            margin-bottom: 10px;
        }


        /* Sidebar navigation */

        [data-testid="stSidebar"] .stRadio
        [role="radiogroup"] {

            gap: 6px;
        }

        [data-testid="stSidebar"] .stRadio
        [role="radiogroup"] > label {

            padding: 13px 14px;

            border-radius: 12px;

            border: 1px solid transparent;

            transition: all 0.2s ease;

            cursor: pointer;
        }

        [data-testid="stSidebar"] .stRadio
        [role="radiogroup"] > label > div:first-child {

            display: none;
        }

        [data-testid="stSidebar"] .stRadio
        [role="radiogroup"] > label:hover {

            background: rgba(0, 217, 255, 0.07);

            border-color: var(--border);
        }

        [data-testid="stSidebar"] .stRadio
        [role="radiogroup"] > label:has(input:checked) {

            background: linear-gradient(
                110deg,
                rgba(0, 217, 255, 0.17),
                rgba(37, 99, 235, 0.07)
            );

            border: 1px solid rgba(0, 217, 255, 0.40);

            box-shadow:
                0 0 18px rgba(0, 217, 255, 0.09),
                inset 0 1px 0 rgba(255, 255, 255, 0.08);
        }

        [data-testid="stSidebar"] .stRadio
        [role="radiogroup"] > label:has(input:checked) p {

            color: #67E8F9;
            font-weight: 600;
        }

        [data-testid="stSidebar"] .stRadio
        [role="radiogroup"] > label:focus-within {

            outline: 1px solid var(--cyan);
        }


        /* Typography */

        h1, h2, h3, h4 {

            color: var(--text);
            letter-spacing: -0.6px;
        }

        h1 {
            font-weight: 750;
        }

        h2, h3 {
            font-weight: 600;
        }

        [data-testid="stCaptionContainer"] {
            color: var(--muted);
        }

        .page-title {

            font-size: 34px;
            font-weight: 700;
            letter-spacing: -1px;
            line-height: 1.2;
            margin-bottom: 5px;
        }

        .page-description {

            color: var(--muted);
            font-size: 14px;
            margin-bottom: 22px;
        }

        .muted-text {

            color: var(--muted);
            font-size: 13px;
        }


        /* Transparent glass containers */

        .glass-card,
        [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stVerticalBlock"][border="true"] {

            background: var(--glass-gradient);

            border: 1px solid var(--border);

            border-radius: var(--radius);

            backdrop-filter: blur(22px);
            -webkit-backdrop-filter: blur(22px);

            box-shadow:
                0 8px 30px rgba(0, 0, 0, 0.18),
                inset 0 1px 0 rgba(255, 255, 255, 0.07);
        }

        .glass-card {

            padding: 24px;

            transition:
                border-color 0.25s ease,
                box-shadow 0.25s ease,
                transform 0.25s ease;
        }

        .glass-card:hover {

            border-color: rgba(0, 217, 255, 0.38);

            box-shadow:
                0 0 22px rgba(0, 217, 255, 0.08),
                0 8px 30px rgba(0, 0, 0, 0.20);
        }


        /* Metric cards */

        [data-testid="stMetric"] {

            background: var(--glass-gradient);

            border: 1px solid var(--border);

            border-radius: 16px;

            padding: 18px;

            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);

            box-shadow:
                inset 0 1px 0 rgba(255, 255, 255, 0.06);

            transition: all 0.25s ease;

            min-height: 105px;
        }

        [data-testid="stMetric"]:hover {

            transform: translateY(-2px);

            border-color: rgba(0, 217, 255, 0.38);

            box-shadow:
                0 0 20px rgba(0, 217, 255, 0.08);
        }

        [data-testid="stMetricLabel"] {

            color: var(--muted);
        }

        [data-testid="stMetricValue"] {

            color: var(--text);

            font-weight: 700;
        }


        /* Buttons */

        .stButton > button,
        .stFormSubmitButton > button {

            background: linear-gradient(
                135deg,
                rgba(0, 217, 255, 0.14),
                rgba(37, 99, 235, 0.07)
            );

            color: var(--text);

            border: 1px solid rgba(0, 217, 255, 0.32);

            border-radius: 11px;

            font-weight: 600;

            min-height: 40px;

            backdrop-filter: blur(12px);

            transition: all 0.2s ease;
        }

        .stButton > button:hover,
        .stFormSubmitButton > button:hover {

            color: #FFFFFF;

            border-color: var(--cyan);

            background: rgba(0, 217, 255, 0.16);

            box-shadow:
                0 0 20px rgba(0, 217, 255, 0.15);
        }

        .stDownloadButton > button {

            background: rgba(0, 217, 255, 0.04);

            border: 1px solid var(--border);

            border-radius: 10px;

            color: var(--cyan);
        }

        .stDownloadButton > button:hover {

            border-color: var(--cyan);

            background: rgba(0, 217, 255, 0.10);
        }


        /* Input fields */

        .stTextInput input,
        .stDateInput input,
        .stNumberInput input {

            background: transparent;

            color: var(--text);
        }

        [data-baseweb="input"],
        [data-baseweb="select"] > div {

            background: rgba(160, 210, 255, 0.045);

            border: 1px solid var(--border);

            border-radius: 11px;

            backdrop-filter: blur(15px);
        }

        [data-baseweb="input"]:focus-within {

            border-color: var(--cyan);

            box-shadow:
                0 0 14px rgba(0, 217, 255, 0.10);
        }


        /* Search form */

        [data-testid="stForm"] {

            background: transparent;

            border: none;

            padding: 0;
        }


        /* Charts and tables */

        [data-testid="stPlotlyChart"] {

            background: var(--glass-gradient);

            border: 1px solid var(--border);

            border-radius: 18px;

            padding: 12px;

            backdrop-filter: blur(20px);

            overflow: hidden;
        }

        [data-testid="stDataFrame"] {

            border: 1px solid var(--border);

            border-radius: 14px;

            overflow: hidden;
        }


        /* Expanders */

        [data-testid="stExpander"] {

            background: rgba(160, 210, 255, 0.035);

            border: 1px solid var(--border);

            border-radius: 13px;

            backdrop-filter: blur(15px);
        }


        /* Internal section tabs */

        .stTabs [data-baseweb="tab-list"] {

            gap: 8px;

            background: rgba(160, 210, 255, 0.035);

            padding: 6px;

            border-radius: 12px;
        }

        .stTabs [data-baseweb="tab"] {

            border-radius: 8px;

            padding: 10px 16px;

            color: var(--muted);
        }

        .stTabs [aria-selected="true"] {

            background: rgba(0, 217, 255, 0.12);

            color: var(--cyan);
        }


        /* Weather hero card */

        .weather-hero {

            position: relative;

            overflow: hidden;

            background:
                radial-gradient(
                    ellipse at 85% 15%,
                    rgba(0, 170, 230, 0.23),
                    transparent 60%
                ),
                linear-gradient(
                    135deg,
                    rgba(160, 210, 255, 0.13),
                    rgba(80, 140, 190, 0.025)
                );

            border: 1px solid rgba(160, 220, 255, 0.30);

            border-radius: 24px;

            padding: 30px;

            backdrop-filter: blur(24px);
            -webkit-backdrop-filter: blur(24px);

            box-shadow:
                0 0 28px rgba(0, 217, 255, 0.07),
                inset 0 1px 0 rgba(255, 255, 255, 0.12);
        }

        .weather-temperature {

            font-size: clamp(48px, 7vw, 88px);

            font-weight: 750;

            line-height: 1.15;

            color: #FFFFFF;
        }

        .weather-emoji {

            font-size: clamp(64px, 8vw, 110px);

            filter: drop-shadow(
                0 0 22px rgba(200, 230, 255, 0.18)
            );
        }


        /* Forecast cards */

        .forecast-card {

            background: var(--glass-gradient);

            border: 1px solid var(--border);

            border-radius: 16px;

            padding: 16px 10px;

            text-align: center;

            min-height: 155px;

            backdrop-filter: blur(18px);

            transition: all 0.25s ease;
        }

        .forecast-card:hover {

            transform: translateY(-4px);

            border-color: rgba(0, 217, 255, 0.50);

            box-shadow:
                0 0 18px rgba(0, 217, 255, 0.10);
        }

        .forecast-emoji {

            font-size: 38px;

            margin: 8px 0;
        }

        .forecast-temperature {

            font-size: 21px;

            font-weight: 700;

            color: var(--text);
        }


        /* Scrollbar */

        ::-webkit-scrollbar {

            width: 7px;
            height: 7px;
        }

        ::-webkit-scrollbar-track {

            background: transparent;
        }

        ::-webkit-scrollbar-thumb {

            background: rgba(100, 180, 220, 0.22);

            border-radius: 10px;
        }

        ::-webkit-scrollbar-thumb:hover {

            background: rgba(0, 217, 255, 0.40);
        }


        /* Smaller screens */

        @media (max-width: 768px) {

            .block-container {

                padding-left: 1rem;
                padding-right: 1rem;
            }

            .page-title {
                font-size: 27px;
            }

            .weather-hero {
                padding: 20px;
            }

            .glass-card {
                padding: 16px;
            }
        }

                footer {
            visibility: hidden;
        }

        /* Prevent metric value truncation */

        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] > div {

            font-size: clamp(20px, 1.8vw, 28px) !important;
            white-space: normal !important;
            overflow: visible !important;
            text-overflow: unset !important;
            overflow-wrap: anywhere;
            line-height: 1.3;
        }

        [data-testid="stMetricLabel"] {
            white-space: normal !important;
        }

        </style>
        """,
        unsafe_allow_html=True
    )