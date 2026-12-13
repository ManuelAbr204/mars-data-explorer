from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data/processed"

MARS_RADIUS_KM = 3389.5

ORANGE = "#E07A35"
BLUE = "#4285B4"
RED = "#EF4444"
GREEN = "#3A9D78"


st.set_page_config(
    page_title="Mars Data Explorer",
    page_icon="🔴",
    layout="wide"
)


@st.cache_data
def load_weather():
    return pd.read_csv(
        DATA_DIR / "mars_weather_clean.csv",
        parse_dates=["terrestrial_date"],
        dtype={"min_temp_outlier": "boolean"}
    )


@st.cache_data
def load_craters():
    return pd.read_csv(
        DATA_DIR / "mars_craters_clean.csv"
    )


st.sidebar.title("🔴 Mars Data Explorer")

page = st.sidebar.radio(
    "Navigation",
    [
        "Mission Overview",
        "Weather Analysis",
        "Impact Craters",
        "Data & Methodology"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "Independent planetary data science project"
)

if st.sidebar.button("Reload local data"):
    st.cache_data.clear()
    st.rerun()


# PAGE 1: Mission Overview
if page == "Mission Overview":

    st.title("🔴 Mars Data Explorer")

    st.markdown(
        "### Exploring the Red Planet through data"
    )

    st.write(
        "An interactive planetary data analytics platform "
        "combining Curiosity rover weather observations "
        "with a global catalog of Martian impact craters."
    )

    try:
        weather = load_weather()
        craters = load_craters()
    except FileNotFoundError:
        st.error(
            "Local datasets are missing. "
            "Run the data processing scripts first."
        )
        st.stop()

    anomalies = int(
        weather["min_temp_outlier"].sum()
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Weather Records",
        f"{len(weather):,}"
    )

    c2.metric(
        "Impact Craters",
        f"{len(craters):,}"
    )

    c3.metric(
        "Temperature Anomalies",
        anomalies
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Atmospheric Science")
        st.write(
            "Analyze seasonal temperature and pressure "
            "cycles recorded at Gale Crater."
        )

        image = (
            BASE_DIR / "outputs/figures/"
            "02_seasonal_pressure.png"
        )

        if image.exists():
            st.image(str(image))

    with right:
        st.subheader("Planetary Geology")
        st.write(
            "Explore crater distributions and the "
            "differences between Martian hemispheres."
        )

        image = (
            BASE_DIR / "outputs/figures/"
            "05_global_crater_map.png"
        )

        if image.exists():
            st.image(str(image))


# PAGE 2: Weather Analysis
elif page == "Weather Analysis":

    st.title("🌡️ Mars Weather Analysis")

    try:
        df = load_weather()
    except FileNotFoundError:
        st.error("Run python main.py first.")
        st.stop()

    first_sol = int(df["sol"].min())
    last_sol = int(df["sol"].max())

    selected_range = st.sidebar.slider(
        "Mission Sol Range",
        min_value=first_sol,
        max_value=last_sol,
        value=(first_sol, last_sol)
    )

    df = df[
        df["sol"].between(*selected_range)
    ].copy()

    if df.empty:
        st.warning("No records in this range.")
        st.stop()

    flagged = df[
        df["min_temp_outlier"].fillna(False)
    ]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Records",
        f"{len(df):,}"
    )

    c2.metric(
        "Avg. Minimum Temperature",
        f"{df['min_temp'].mean():.1f} °C"
    )

    c3.metric(
        "Avg. Pressure",
        f"{df['pressure'].mean():.1f} Pa"
    )

    c4.metric(
        "Flagged Anomalies",
        len(flagged)
    )

    # Reindex to preserve missing mission sols
    series = (
        df.set_index("sol")
        .reindex(
            range(
                selected_range[0],
                selected_range[1] + 1
            )
        )
    )

    st.subheader("Air Temperature History")

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=series.index,
        y=series["max_temp"],
        name="Maximum temperature",
        line=dict(color=ORANGE)
    ))

    fig.add_trace(go.Scatter(
        x=series.index,
        y=series["min_temp"],
        name="Minimum temperature",
        line=dict(color=BLUE)
    ))

    if st.checkbox(
        "Show flagged anomalies",
        value=True
    ):
        fig.add_trace(go.Scatter(
            x=flagged["sol"],
            y=flagged["min_temp"],
            mode="markers",
            name="Flagged readings",
            marker=dict(color=RED, size=7)
        ))

    fig.update_layout(
        xaxis_title="Mission Sol",
        yaxis_title="Air Temperature (°C)",
        height=450,
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Seasonal Atmospheric Pressure")

    valid = df.dropna(
        subset=["ls", "pressure"]
    )

    pressure_fig = px.scatter(
        valid,
        x="ls",
        y="pressure",
        opacity=0.4,
        color_discrete_sequence=[ORANGE],
        labels={
            "ls": "Solar Longitude (°)",
            "pressure": "Pressure (Pa)"
        }
    )

    if not valid.empty:
        bins = valid["ls"] // 5 * 5 + 2.5

        median = valid.groupby(bins)[
            "pressure"
        ].median()

        pressure_fig.add_trace(go.Scatter(
            x=median.index,
            y=median.values,
            name="Seasonal median",
            line=dict(color=RED, width=3)
        ))

    pressure_fig.update_xaxes(range=[0, 360])

    st.plotly_chart(
        pressure_fig,
        use_container_width=True
    )

    st.subheader("Daily Temperature Range")

    valid_min = (
        series["min_temp_outlier"]
        .eq(False)
        .fillna(False)
    )

    temp_range = series["temperature_range"].where(
        valid_min
        & series["temperature_range"].ge(0)
    )

    rolling = temp_range.rolling(
        30,
        min_periods=15
    ).mean()

    range_fig = go.Figure()

    range_fig.add_trace(go.Scatter(
        x=series.index,
        y=temp_range,
        name="Daily range",
        line=dict(color="gray")
    ))

    range_fig.add_trace(go.Scatter(
        x=series.index,
        y=rolling,
        name="30-sol rolling average",
        line=dict(color=ORANGE, width=3)
    ))

    range_fig.update_layout(
        xaxis_title="Mission Sol",
        yaxis_title="Temperature Difference (°C)"
    )

    st.plotly_chart(
        range_fig,
        use_container_width=True
    )

    st.subheader("Anomaly Detection Report")

    st.caption(
        "A flagged reading is not necessarily a sensor error."
    )

    st.dataframe(
        flagged[[
            "sol",
            "terrestrial_date",
            "min_temp",
            "min_temp_rolling_median",
            "min_temp_deviation"
        ]],
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download selected weather data",
        df.to_csv(index=False),
        file_name="mars_weather_selection.csv",
        mime="text/csv"
    )


# PAGE 3: Impact Craters
elif page == "Impact Craters":

    st.title("☄️ Martian Impact Craters")

    try:
        df = load_craters()
    except FileNotFoundError:
        st.error(
            "Run python -m src.crater_analysis first."
        )
        st.stop()

    minimum = st.sidebar.select_slider(
        "Minimum Crater Diameter (km)",
        options=[1, 2, 5, 10, 20, 50, 100, 500],
        value=1
    )

    df = df[
        df["diameter_km"] >= minimum
    ].copy()

    if df.empty:
        st.warning("No matching craters.")
        st.stop()

    southern = (
        df["latitude"] < 0
    ).mean() * 100

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Matching Craters",
        f"{len(df):,}"
    )

    c2.metric(
        "Median Diameter",
        f"{df['diameter_km'].median():.2f} km"
    )

    c3.metric(
        "Southern Hemisphere",
        f"{southern:.1f}%"
    )

    st.subheader("Global Crater Distribution")

    # Aggregate coordinates before plotting
    counts, lat_edges, lon_edges = np.histogram2d(
        df["latitude"],
        df["longitude"],
        bins=[90, 180],
        range=[[-90, 90], [-180, 180]]
    )

    lat_centers = (
        lat_edges[:-1] + lat_edges[1:]
    ) / 2

    lon_centers = (
        lon_edges[:-1] + lon_edges[1:]
    ) / 2

    map_fig = go.Figure(go.Heatmap(
        x=lon_centers,
        y=lat_centers,
        z=np.log10(counts + 1),
        customdata=counts.astype(int),
        colorscale="Inferno",
        colorbar=dict(title="log10(count + 1)"),
        hovertemplate=(
            "Longitude: %{x}°<br>"
            "Latitude: %{y}°<br>"
            "Crater count: %{customdata}"
            "<extra></extra>"
        )
    ))

    map_fig.update_layout(
        xaxis_title="Longitude (°)",
        yaxis_title="Latitude (°)",
        height=450
    )

    map_fig.update_yaxes(
        scaleanchor="x",
        scaleratio=1
    )

    st.plotly_chart(
        map_fig,
        use_container_width=True
    )

    st.caption(
        "Counts per 2° × 2° coordinate cell, "
        "not area-normalized density."
    )

    st.subheader("Area-Normalized Latitude Density")

    edges = np.arange(-90, 91, 10)

    lat_counts, _ = np.histogram(
        df["latitude"],
        bins=edges
    )

    areas = (
        2 * np.pi * MARS_RADIUS_KM ** 2
        * (
            np.sin(np.radians(edges[1:]))
            - np.sin(np.radians(edges[:-1]))
        )
    )

    centers = (edges[:-1] + edges[1:]) / 2

    density = pd.DataFrame({
        "latitude": centers,
        "density": lat_counts / areas * 1_000_000,
        "hemisphere": np.where(
            centers < 0,
            "Southern",
            "Northern"
        )
    })

    density_fig = px.bar(
        density,
        x="latitude",
        y="density",
        color="hemisphere",
        color_discrete_map={
            "Southern": ORANGE,
            "Northern": BLUE
        },
        labels={
            "latitude": "Latitude (°)",
            "density": "Craters per Million km²"
        }
    )

    st.plotly_chart(
        density_fig,
        use_container_width=True
    )

    left, right = st.columns(2)

    with left:
        st.subheader("Diameter Distribution")

        upper = max(
            float(df["diameter_km"].max()),
            minimum * 1.01
        )

        bins = np.geomspace(
            minimum,
            upper,
            40
        )

        size_counts, size_edges = np.histogram(
            df["diameter_km"],
            bins=bins
        )

        sizes = np.sqrt(
            size_edges[:-1] * size_edges[1:]
        )

        size_fig = go.Figure(go.Bar(
            x=sizes,
            y=size_counts,
            width=np.diff(size_edges),
            marker_color=ORANGE
        ))

        size_fig.update_layout(
            xaxis_type="log",
            yaxis_type="log",
            xaxis_title="Diameter (km)",
            yaxis_title="Crater Count"
        )

        st.plotly_chart(
            size_fig,
            use_container_width=True
        )

    with right:
        st.subheader("Hemisphere Comparison")

        comparison = (
            df["hemisphere"]
            .value_counts()
            .reindex(
                ["Northern", "Southern"],
                fill_value=0
            )
            .rename_axis("Hemisphere")
            .reset_index(name="Count")
        )

        hemisphere_fig = px.bar(
            comparison,
            x="Hemisphere",
            y="Count",
            color="Hemisphere",
            color_discrete_map={
                "Northern": BLUE,
                "Southern": ORANGE
            }
        )

        st.plotly_chart(
            hemisphere_fig,
            use_container_width=True
        )

    st.subheader("Largest Recorded Craters")

    st.dataframe(
        df.nlargest(10, "diameter_km"),
        use_container_width=True,
        hide_index=True
    )


# PAGE 4: Data & Methodology
elif page == "Data & Methodology":

    st.title("📚 Data & Methodology")

    st.markdown("""
### Data Sources

- NASA Curiosity REMS weather outreach feed
- Robbins & Hynek (2012) Mars crater database

### Weather Processing

- Numeric and datetime conversion
- Missing value identification
- Preservation of missing mission sols
- Removal of completely empty columns
- Centered 15-sol rolling median
- Anomaly threshold of 15°C

### Crater Processing

- Coordinate and diameter validation
- Duplicate crater ID removal
- Longitude normalization
- Spherical surface-area normalization
- Logarithmic diameter distribution

### Scientific Limitations

Flagged temperatures are statistical anomalies,
not confirmed instrument failures.

The weather feed is intended for public outreach,
not as a replacement for calibrated PDS data.

Crater density is affected by geological history,
surface preservation and detection limitations.

The area calculations approximate Mars as a sphere.

### References

- [NASA Planetary Data System](https://pds.nasa.gov/)
- [Mars Crater Database](https://craters.sjrdesign.net/)
- [Robbins & Hynek (2012)](https://doi.org/10.1029/2011JE003966)

### About

Independent portfolio project developed with
Python, Pandas, NumPy, Matplotlib, Plotly
and Streamlit.

Not affiliated with or endorsed by NASA.
    """)
