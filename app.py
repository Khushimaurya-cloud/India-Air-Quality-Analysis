
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

st.set_page_config(
    page_title="India Air Quality Dashboard",
    page_icon="🌍",
    layout="wide"
)

# Colour Theme

PURPLE = "#563A7A"
TEAL = "#249C99"
LIGHT_PURPLE = "#A995C8"
LIGHT_TEAL = "#8CCBC5"
DARK = "#393344"
GRID = "#EAE6EF"

# Dashboard CSS

st.markdown("""
<style>
.stApp {
    background-color: #F5F2F8;
}

[data-testid="stSidebar"] {
    background-color: #EAE3F1;
}

h1 {
    color: #563A7A !important;
    font-weight: 700;
}

h2, h3 {
    color: #563A7A !important;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E4DCEB;
}

[data-testid="stMetricLabel"] {
    color: #6C6079;
}

[data-testid="stMetricValue"] {
    color: #563A7A;
    font-weight: 700;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: white;
    border: 1px solid #E4DCEB;
    border-radius: 14px;
    padding: 14px;
}

[data-testid="stExpander"] {
    background-color: white;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# Load Dataset

df = pd.read_csv("air_quality_daily.csv")

df["date"] = pd.to_datetime(df["date"])
df["year"] = df["date"].dt.year


# Header

st.title("India Air Quality Dashboard")

st.markdown(
    "### Air Quality Analysis Across 50 Indian Cities"
)

st.caption(
    "Explore AQI trends, pollution levels and city-wise air quality | 2022–2026"
)


# Sidebar Filters

st.sidebar.title("Dashboard Filters")

years = sorted(df["year"].dropna().unique())
cities = sorted(df["city"].dropna().unique())

st.sidebar.markdown("**Select your filters below**")

selected_year = st.sidebar.selectbox(
    "Year",
    ["All Years"] + years
)

selected_city = st.sidebar.selectbox(
    "City",
    ["All Cities"] + cities
)

st.sidebar.divider()

st.sidebar.caption(
    "Use filters to explore the air quality data."
)


# Apply Filters

filtered_df = df.copy()

if selected_year != "All Years":
    filtered_df = filtered_df[
        filtered_df["year"] == selected_year
    ]

if selected_city != "All Cities":
    filtered_df = filtered_df[
        filtered_df["city"] == selected_city
    ]


# Empty Data Check

if filtered_df.empty:
    st.warning("No records available for the selected filters.")
    st.stop()


# KPI Section

st.subheader("Key Performance Indicators")

kpi1, kpi2, kpi3 = st.columns(3)

kpi1.metric(
    "Total Records",
    f"{len(filtered_df):,}"
)

kpi2.metric(
    "Average AQI",
    f"{filtered_df['india_aqi'].mean():.2f}"
)

kpi3.metric(
    "Total Cities",
    f"{filtered_df['city'].nunique():,}"
)

st.divider()


# Dataset Overview

with st.expander("View Dataset Overview"):

    columns = [
        "date",
        "city",
        "india_aqi",
        "india_aqi_category",
        "dominant_pollutant",
        "pm2_5_mean",
        "pm10_mean",
        "no2_mean",
        "so2_mean"
    ]

    st.dataframe(
        filtered_df[columns],
        use_container_width=True,
        height=250
    )


# Prepare Chart Data

yearly = filtered_df.groupby(
    "year"
)["india_aqi"].mean()

city_aqi = (
    filtered_df.groupby("city")["india_aqi"]
    .mean()
    .sort_values(ascending=False)
    .head(10)
)

category = filtered_df[
    "india_aqi_category"
].value_counts()

monthly = filtered_df.groupby(
    filtered_df["date"].dt.to_period("M")
)["india_aqi"].mean()

monthly.index = monthly.index.to_timestamp()

pm = filtered_df[
    ["pm2_5_mean", "pm10_mean"]
].mean()

comparison = filtered_df[
    filtered_df["city"].isin(
        ["Mumbai", "Delhi", "Pune"]
    )
].groupby("city")["india_aqi"].mean()


# Common Chart Styling

def style_chart(fig, ax):
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.spines["left"].set_color(GRID)
    ax.spines["bottom"].set_color(GRID)

    ax.tick_params(
        axis="both",
        colors=DARK,
        labelsize=8
    )

    ax.grid(
        axis="y",
        color=GRID,
        linewidth=0.8
    )

    ax.set_axisbelow(True)

    fig.tight_layout()
    return fig


# Charts Heading

st.subheader("Air Quality Insights")

st.caption(
    "Visual analysis of AQI trends, city pollution and pollutant levels"
)


# ROW 1: YEARLY AQI AND TOP CITIES

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):

        st.markdown("**01 | Year-wise Average AQI**")

        fig, ax = plt.subplots(figsize=(6, 3.2))

        bars = ax.bar(
            yearly.index.astype(str),
            yearly.values,
            color=PURPLE,
            width=0.55
        )

        ax.set_ylabel("Average AQI", fontsize=9)
        ax.set_xlabel("Year", fontsize=9)

        ax.bar_label(
            bars,
            fmt="%.1f",
            padding=4,
            fontsize=8
        )

        ax.margins(y=0.15)

        style_chart(fig, ax)

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)


with col2:
    with st.container(border=True):

        st.markdown("**02 | Top 10 Most Polluted Cities**")

        fig, ax = plt.subplots(figsize=(6, 3.2))

        bars = ax.barh(
            city_aqi.index[::-1],
            city_aqi.values[::-1],
            color=TEAL,
            height=0.62
        )

        ax.set_xlabel("Average AQI", fontsize=9)

        ax.bar_label(
            bars,
            fmt="%.1f",
            padding=4,
            fontsize=8
        )

        ax.grid(axis="x", color=GRID)
        ax.grid(axis="y", visible=False)
        ax.set_axisbelow(True)

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        fig.patch.set_facecolor("white")
        ax.set_facecolor("white")
        fig.tight_layout()

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)


# ROW 2: DONUT AND MONTHLY TREND

col3, col4 = st.columns(2)

with col3:
    with st.container(border=True):

        st.markdown("**03 | AQI Category Distribution**")

        fig, ax = plt.subplots(figsize=(6, 3.2))

        category_colors = {
            "Moderate": PURPLE,
            "Satisfactory": TEAL,
            "Poor": LIGHT_PURPLE,
            "Very Poor": LIGHT_TEAL,
            "Good": "#735B91",
            "Severe": "#5CBBB4"
        }

        donut_colors = [
            category_colors.get(name, PURPLE)
            for name in category.index
        ]

        wedges, _, autotexts = ax.pie(
            category.values,
            startangle=90,
            counterclock=False,
            colors=donut_colors,
            autopct=lambda p: f"{p:.1f}%" if p >= 5 else "",
            pctdistance=0.78,
            wedgeprops={
                "width": 0.38,
                "edgecolor": "white",
                "linewidth": 2
            }
        )

        for text in autotexts:
            text.set_fontsize(8)
            text.set_color(DARK)

        ax.legend(
            wedges,
            category.index,
            title="AQI Category",
            loc="center left",
            bbox_to_anchor=(0.92, 0.5),
            fontsize=8,
            title_fontsize=9,
            frameon=False
        )

        ax.set_aspect("equal")
        fig.patch.set_facecolor("white")
        fig.tight_layout()

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)


with col4:
    with st.container(border=True):

        st.markdown("**04 | Monthly AQI Trend**")

        fig, ax = plt.subplots(figsize=(6, 3.2))

        x = np.arange(len(monthly))

        ax.plot(
            x,
            monthly.values,
            color=TEAL,
            linewidth=2.3,
            marker="o",
            markersize=3.5,
            markerfacecolor=PURPLE
        )

        # Show only every third month label

        tick_positions = np.arange(
            0,
            len(monthly),
            3
        )

        ax.set_xticks(tick_positions)

        ax.set_xticklabels(
            [
                monthly.index[i].strftime("%b %Y")
                for i in tick_positions
            ],
            rotation=35,
            ha="right"
        )

        ax.set_ylabel("Average AQI", fontsize=9)
        ax.grid(color=GRID, alpha=0.8)

        style_chart(fig, ax)

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)


# ROW 3: POLLUTANT AND CITY COMPARISON

col5, col6 = st.columns(2)

with col5:
    with st.container(border=True):

        st.markdown("**05 | PM2.5 vs PM10 Comparison**")

        fig, ax = plt.subplots(figsize=(6, 3.2))

        labels = ["PM2.5", "PM10"]

        bars = ax.bar(
            labels,
            pm.values,
            color=[PURPLE, TEAL],
            width=0.5
        )

        ax.set_ylabel("Average Level", fontsize=9)

        ax.bar_label(
            bars,
            fmt="%.2f",
            padding=4,
            fontsize=9
        )

        ax.margins(y=0.15)

        style_chart(fig, ax)

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)


with col6:
    with st.container(border=True):

        st.markdown("**06 | Mumbai vs Delhi vs Pune**")

        fig, ax = plt.subplots(figsize=(6, 3.2))

        city_palette = [
            PURPLE,
            TEAL,
            LIGHT_PURPLE
        ]

        bars = ax.bar(
            comparison.index,
            comparison.values,
            color=[
                city_palette[i % len(city_palette)]
                for i in range(len(comparison))
            ],
            width=0.5
        )

        ax.set_ylabel("Average AQI", fontsize=9)

        ax.bar_label(
            bars,
            fmt="%.1f",
            padding=4,
            fontsize=9
        )

        ax.margins(y=0.15)

        style_chart(fig, ax)

        st.pyplot(fig, use_container_width=True)
        plt.close(fig)


# Footer

st.divider()

st.caption(
    "India Air Quality Analysis | Python | Pandas | Matplotlib | Streamlit"
)

