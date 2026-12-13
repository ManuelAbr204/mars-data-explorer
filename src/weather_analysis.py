
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR / "data/processed/mars_weather_clean.csv"
)

OUTPUT_DIR = BASE_DIR / "outputs/figures"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# Visualization colors
ORANGE = "#E07A35"
BLUE = "#4285B4"
RED = "#D64045"
GREEN = "#3A9D78"
GRAY = "#64748B"


def load_data():
    df = pd.read_csv(
        DATA_PATH,
        dtype={"min_temp_outlier": "boolean"}
    )

    df = df.sort_values("sol")
    df = df.set_index("sol")

    # Preserve missing mission days in time-series plots
    return df.reindex(
        range(df.index.min(), df.index.max() + 1)
    )


def save_figure(fig, filename):
    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"Saved: {filename}")


# Chart 1: Temperature history
def plot_temperature_history(df):
    fig, ax = plt.subplots(figsize=(15, 6))

    ax.plot(
        df.index,
        df["max_temp"],
        color=ORANGE,
        linewidth=0.8,
        label="Maximum air temperature"
    )

    ax.plot(
        df.index,
        df["min_temp"],
        color=BLUE,
        linewidth=0.8,
        label="Minimum air temperature"
    )

    outliers = df[
        df["min_temp_outlier"].fillna(False)
    ]

    ax.scatter(
        outliers.index,
        outliers["min_temp"],
        color=RED,
        s=12,
        label="Flagged readings",
        zorder=3
    )

    ax.set_title(
        "Mars Air Temperature History - Gale Crater",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Mission Sol")
    ax.set_ylabel("Air Temperature (°C)")
    ax.legend()
    ax.grid(alpha=0.2)

    save_figure(fig, "01_temperature_history.png")


# Chart 2: Seasonal atmospheric pressure
def plot_seasonal_pressure(df):
    valid = df.dropna(subset=["ls", "pressure"])

    fig, ax = plt.subplots(figsize=(12, 6))

    ax.scatter(
        valid["ls"],
        valid["pressure"],
        color=ORANGE,
        s=8,
        alpha=0.3,
        label="Daily pressure"
    )

    # Group measurements into 5-degree seasonal bins
    seasonal_bins = valid["ls"] // 5 * 5 + 2.5

    seasonal_median = (
        valid.groupby(seasonal_bins)["pressure"]
        .median()
    )

    ax.plot(
        seasonal_median.index,
        seasonal_median.values,
        color=RED,
        linewidth=2.5,
        label="Median pressure (5° bins)"
    )

    ax.set_title(
        "Seasonal Atmospheric Pressure on Mars",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Solar Longitude Ls (°)")
    ax.set_ylabel("Atmospheric Pressure (Pa)")
    ax.set_xlim(0, 360)
    ax.set_xticks(range(0, 361, 45))
    ax.legend()
    ax.grid(alpha=0.2)

    save_figure(fig, "02_seasonal_pressure.png")


# Chart 3: Daily temperature range
def plot_temperature_range(df):
    # Only use assessed and unflagged minimum temperatures
    valid = df["min_temp_outlier"].eq(False).fillna(False)

    temperature_range = df["temperature_range"].where(
        valid & df["temperature_range"].ge(0)
    )

    rolling_average = temperature_range.rolling(
        window=30,
        min_periods=15
    ).mean()

    fig, ax = plt.subplots(figsize=(15, 6))

    ax.plot(
        df.index,
        temperature_range,
        color=GRAY,
        alpha=0.4,
        linewidth=0.7,
        label="Daily temperature range"
    )

    ax.plot(
        df.index,
        rolling_average,
        color=ORANGE,
        linewidth=2,
        label="30-sol rolling average"
    )

    ax.set_title(
        "Daily Temperature Range on Mars",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Mission Sol")
    ax.set_ylabel("Temperature Difference (°C)")
    ax.legend()
    ax.grid(alpha=0.2)

    save_figure(fig, "03_temperature_range.png")


# Chart 4: Temperature anomaly detection
def plot_anomaly_detection(df):
    # Focus on the anomaly cluster in 2024
    zoom = df.loc[4080:4310]

    outliers = zoom[
        zoom["min_temp_outlier"].fillna(False)
    ]

    fig, ax = plt.subplots(figsize=(15, 6))

    ax.plot(
        zoom.index,
        zoom["min_temp"],
        color=BLUE,
        linewidth=1.2,
        label="Measured minimum temperature"
    )

    ax.plot(
        zoom.index,
        zoom["min_temp_rolling_median"],
        color=GREEN,
        linewidth=2,
        label="15-sol rolling median"
    )

    ax.fill_between(
        zoom.index,
        zoom["min_temp_rolling_median"] - 15,
        zoom["min_temp_rolling_median"] + 15,
        color=GREEN,
        alpha=0.12,
        label="15°C deviation threshold"
    )

    ax.scatter(
        outliers.index,
        outliers["min_temp"],
        color=RED,
        s=40,
        label="Flagged anomalies",
        zorder=3
    )

    ax.set_title(
        "Temperature Anomaly Detection - 2024",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Mission Sol")
    ax.set_ylabel("Minimum Air Temperature (°C)")
    ax.legend()
    ax.grid(alpha=0.2)

    save_figure(fig, "04_anomaly_detection.png")


def main():
    print("\nMARS WEATHER VISUALIZATION")
    print("=" * 50)

    df = load_data()

    plot_temperature_history(df)
    plot_seasonal_pressure(df)
    plot_temperature_range(df)
    plot_anomaly_detection(df)

    print("\nAll visualizations successfully created!")


if __name__ == "__main__":
    main()
