# 🔴 Mars Data Explorer

![Python](https://img.shields.io/badge/Python-3.13-blue)
[![Python Tests](https://github.com/ManuelAbr204/mars-data-explorer/actions/workflows/tests.yml/badge.svg)](https://github.com/ManuelAbr204/mars-data-explorer/actions/workflows/tests.yml)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![Tests](https://img.shields.io/badge/Tests-19-green)
![Dashboard Overview](assets/screenshots/screen1.png)
![Weather Analysis](assets/screenshots/screen2.png)
![Impact Craters](assets/screenshots/screen3.png)



**Exploring the Red Planet through data.**

An independent planetary data science project combining Curiosity rover weather observations with a global catalog of Martian impact craters.

Built with Python, Pandas, NumPy, Matplotlib, Plotly, Streamlit and Pytest.

![Seasonal Atmospheric Pressure](outputs/figures/02_seasonal_pressure.png)

## Project Overview

Mars Data Explorer investigates atmospheric patterns and geological characteristics of Mars through reproducible data processing, scientific visualization and interactive exploration.

The project includes an ETL pipeline, statistical anomaly detection, geospatial analysis, an interactive web application and automated tests.

## Results at a Glance

| Metric | Analyzed snapshot |
|---|---:|
| Weather records | 4,745 |
| Mission sol range | 1–4,995 |
| Missing mission sols | 250 |
| Assessed temperature readings | 4,714 |
| Flagged temperature anomalies | 43 |
| Anomaly rate | 0.91% |
| Processed crater records | 384,345 |
| Median crater diameter | 1.53 km |
| Scientific visualizations | 8 |
| Automated tests implemented | 19 |

## Key Findings

### Atmospheric Pressure

Atmospheric pressure exhibits a recurring seasonal cycle associated with the condensation and sublimation of carbon dioxide at the Martian polar caps.

The plotted seasonal median ranges approximately from 712 Pa to 895 Pa.

### Temperature Anomaly Detection

A centered 15-sol rolling median with a 15°C deviation threshold identified 43 statistically unusual minimum-temperature readings.

Missing mission days were explicitly represented in the rolling window without inventing replacement measurements.

![Temperature Anomaly Detection](outputs/figures/04_anomaly_detection.png)

### The 2018 Global Dust Storm

The daily temperature range shows a pronounced reduction around mission sol 2100.

This pattern is consistent with published observations of the 2018 global Martian dust storm. Additional atmospheric observations would be required to independently establish causation.

![Daily Temperature Range](outputs/figures/03_temperature_range.png)

### Global Crater Distribution

The processed crater catalog contains 233,451 records in the southern hemisphere and 150,894 in the northern hemisphere.

The southern hemisphere exhibits approximately 55% higher cataloged crater density, consistent with the large-scale geological differences between the Martian hemispheres.

![Global Crater Distribution](outputs/figures/05_global_crater_map.png)

### Area-Normalized Crater Density

Latitude bands are normalized by their spherical surface area to account for the decreasing size of geographic bands toward the poles.

![Crater Density by Latitude](outputs/figures/06_crater_density_latitude.png)

## Interactive Dashboard
The dashboard runs locally. A public cloud deployment
is currently unavailable because the crater data
provider rejects automated download requests.
The Streamlit application includes four sections:

- Mission Overview
- Weather Analysis
- Impact Craters
- Data & Methodology

### Weather Analysis

Explore seasonal atmospheric patterns, temperature
anomalies and interactive mission-sol filtering.

![Weather Analysis](assets/screenshots/dashboard_weather.png)

### Impact Crater Analysis

Explore the global distribution of 384,345 Martian
impact craters with interactive diameter filtering
and area-normalized geographic analysis.

![Impact Crater Analysis](assets/screenshots/dashboard_craters.png)


Features include dynamic mission-sol filtering, crater diameter filtering, interactive Plotly visualizations, anomaly inspection and weather data export.

## Technical Architecture

NASA weather feed → Data extraction → Data cleaning → Anomaly detection → Processed CSV → Visualization and dashboard

Crater catalog → Coordinate validation → Longitude normalization → Spatial aggregation → Area-normalized density → Visualization and dashboard

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Pandas | Data processing |
| NumPy | Numerical computations |
| Requests | HTTP data retrieval |
| Matplotlib | Static scientific visualizations |
| Plotly | Interactive visualizations |
| Streamlit | Web dashboard |
| Pytest | Automated testing |
| GitHub Actions | Continuous integration |

## Local Installation

Requires Python 3.13.

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate the environment using `.venv\Scripts\activate`.

Create the local data directories:

```bash
mkdir -p data/raw data/processed outputs/figures
```

Retrieve and process the weather data:

```bash
python main.py
python -m src.weather_analysis
```

Download the 2012 crater database from the original source, extract the tab-separated file and save it as `data/raw/mars_craters.tsv`.

https://craters.sjrdesign.net/

Process the crater data:

```bash
python -m src.crater_analysis
```

Launch the dashboard:

```bash
python -m streamlit run app.py
```

The application is available locally at http://localhost:8501.

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

The 19 tests cover numeric conversion, missing values, chronological sorting, anomaly detection, missing mission days, coordinate validation, duplicate handling, hemisphere assignment and surface-area calculations.

## Data Sources

### NASA Curiosity REMS Weather Data

https://mars.nasa.gov/rss/api/?feed=weather&category=msl&feedtype=json

Weather snapshot retrieved on December 13, 2026.

The weather feed is intended for public outreach and is not a substitute for calibrated scientific measurements available through NASA's Planetary Data System.

### Robbins & Hynek Mars Crater Database

https://craters.sjrdesign.net/

Robbins, S. J., & Hynek, B. M. (2012). A new global database of Mars impact craters ≥1 km: 1. Database creation, properties, and parameters.

https://doi.org/10.1029/2011JE003966

The analyzed local file contains 384,345 processed records. The original publication reports 384,343 entries. This small discrepancy remains unresolved.

Original datasets are not included in this repository.

## Scientific Limitations

- Statistical anomalies are not necessarily instrument failures.
- The anomaly detection algorithm currently evaluates minimum air temperatures only.
- Missing observations are not interpolated.
- Crater identification and diameter measurements are subject to limitations of the original catalog.
- Geographic area calculations approximate Mars as a sphere.
- The global crater map displays counts per coordinate bin, not area-normalized surface density.

## Future Improvements

- Compare outreach measurements with calibrated PDS records.
- Investigate maximum-temperature anomalies and independently validate dust storm signatures.
- Improve geographic analysis with additional elevation and geological datasets.
- Extend automated testing to the complete data pipeline and dashboard.

## Acknowledgments

Data provided by NASA's Curiosity REMS mission and the Robbins & Hynek Mars crater database.

The initial project concept was inspired by the NASA project guide by @hinnazeejah and extended with geospatial normalization, interactive visualization and automated testing.

Developed as an independent educational portfolio project with AI-assisted programming guidance.

Not affiliated with or endorsed by NASA.