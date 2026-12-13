from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = BASE_DIR / "data/raw/mars_craters.tsv"
OUTPUT_DIR = BASE_DIR / "outputs/figures"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MARS_RADIUS_KM = 3389.5


def load_crater_data():
    df = pd.read_csv(
    DATA_PATH,
    sep="\t",encoding="latin-1",low_memory=False
    )

    df.columns = df.columns.str.strip().str.upper()

    print(f"Original crater records: {len(df)}")

    print("\nAvailable columns:")
    print(df.columns.tolist())

    return df


def clean_crater_data(df):
    columns = {
        "CRATER_ID": "crater_id",
        "LATITUDE_CIRCLE_IMAGE": "latitude",
        "LONGITUDE_CIRCLE_IMAGE": "longitude",
        "DIAM_CIRCLE_IMAGE": "diameter_km"
    }

    clean = df[list(columns)].rename(
        columns=columns
    ).copy()

    numeric_columns = [
        "latitude",
        "longitude",
        "diameter_km"
    ]

    for column in numeric_columns:
        clean[column] = pd.to_numeric(
            clean[column],
            errors="coerce"
        )

    print("\nMissing values:")
    print(clean.isna().sum())

    # Remove incomplete records
    clean = clean.dropna()

    # Validate coordinates and crater diameter
    clean = clean[
        clean["latitude"].between(-90, 90)
        & clean["longitude"].between(-180, 360)
        & clean["diameter_km"].ge(1)
        & np.isfinite(clean["diameter_km"])
    ].copy()

    # Normalize longitude to [-180, 180)
    clean["longitude"] = (
        (clean["longitude"] + 180) % 360
    ) - 180

    # Remove duplicate crater IDs
    clean = clean.drop_duplicates(
        subset="crater_id"
    )

    # Assign hemisphere
    clean["hemisphere"] = np.where(
        clean["latitude"] >= 0,
        "Northern",
        "Southern"
    )

    print(f"\nCleaned crater records: {len(clean)}")
    print(f"Removed records: {len(df) - len(clean)}")

    print("\nCrater diameter statistics (km):")
    print(clean["diameter_km"].describe())

    print("\nCraters by hemisphere:")
    print(clean["hemisphere"].value_counts())

    return clean


def save_figure(fig, filename):
    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"Saved: {filename}")


# Chart 5: Global crater map
def plot_global_crater_map(df):
    fig, ax = plt.subplots(figsize=(16, 8))

    ax.set_facecolor("#201713")

    density = ax.hexbin(
        df["longitude"],
        df["latitude"],
        gridsize=180,
        cmap="inferno",
        bins="log",
        mincnt=1,
        extent=(-180, 180, -90, 90)
    )

    colorbar = fig.colorbar(density, ax=ax)
    colorbar.set_label("Crater Count per Hexagonal Bin")

    ax.set_title(
        "Global Distribution of Martian Impact Craters",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Longitude (°)")
    ax.set_ylabel("Latitude (°)")

    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)

    ax.set_xticks(range(-180, 181, 30))
    ax.set_yticks(range(-90, 91, 30))

    ax.set_aspect("equal")
    ax.grid(alpha=0.15)

    save_figure(fig, "05_global_crater_map.png")


# Chart 6: Area-normalized crater density
def plot_latitude_density(df):
    latitude_edges = np.arange(-90, 91, 10)

    counts, _ = np.histogram(
        df["latitude"],
        bins=latitude_edges
    )

    # Surface area of each latitude band
    lower = np.radians(latitude_edges[:-1])
    upper = np.radians(latitude_edges[1:])

    areas = (
        2 * np.pi * MARS_RADIUS_KM ** 2
        * (np.sin(upper) - np.sin(lower))
    )

    density = counts / areas * 1_000_000

    centers = (
        latitude_edges[:-1]
        + latitude_edges[1:]
    ) / 2

    colors = np.where(
        centers < 0,
        "#E07A35",
        "#4285B4"
    )

    fig, ax = plt.subplots(figsize=(12, 6))

    ax.bar(
        centers,
        density,
        width=9,
        color=colors
    )

    ax.axvline(
        0,
        color="black",
        linestyle="--",
        alpha=0.5
    )

    ax.set_title(
        "Area-Normalized Crater Density by Latitude",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Latitude (°)")
    ax.set_ylabel("Craters per Million km²")
    ax.set_xticks(range(-90, 91, 15))
    ax.grid(axis="y", alpha=0.2)

    save_figure(fig, "06_crater_density_latitude.png")

    return pd.DataFrame({
        "latitude_min": latitude_edges[:-1],
        "latitude_max": latitude_edges[1:],
        "crater_count": counts,
        "surface_area_km2": areas,
        "craters_per_million_km2": density
    })


# Chart 7: Crater diameter distribution
def plot_diameter_distribution(df):
    fig, ax = plt.subplots(figsize=(12, 6))

    bins = np.geomspace(
        1,
        df["diameter_km"].max(),
        50
    )

    ax.hist(
        df["diameter_km"],
        bins=bins,
        color="#E07A35",
        edgecolor="white"
    )

    ax.set_xscale("log")
    ax.set_yscale("log")

    ax.set_title(
        "Mars Crater Diameter Distribution",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Crater Diameter (km)")
    ax.set_ylabel("Number of Craters")
    ax.grid(alpha=0.2, which="both")

    save_figure(fig, "07_crater_diameter_distribution.png")


# Chart 8: Hemisphere comparison
def plot_hemisphere_comparison(df):
    counts = (
        df["hemisphere"]
        .value_counts()
        .reindex(["Northern", "Southern"], fill_value=0)
    )

    hemisphere_area = (
        2 * np.pi * MARS_RADIUS_KM ** 2
    )

    density = (
        counts / hemisphere_area * 1_000_000
    )

    fig, ax = plt.subplots(figsize=(8, 6))

    bars = ax.bar(
        density.index,
        density.values,
        color=["#4285B4", "#E07A35"],
        width=0.5
    )

    ax.bar_label(
        bars,
        labels=[
            f"{value:,.0f}" for value in density
        ],
        padding=5
    )

    ax.set_title(
        "Crater Density by Hemisphere",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_ylabel("Craters per Million km²")
    ax.set_ylim(0, density.max() * 1.15)
    ax.grid(axis="y", alpha=0.2)

    save_figure(fig, "08_hemisphere_comparison.png")


def main():
    print("MARS CRATER ANALYSIS")
    print("=" * 50)

    raw_df = load_crater_data()
    df = clean_crater_data(raw_df)

    df.to_csv(
        BASE_DIR / "data/processed/mars_craters_clean.csv",
        index=False
    )

    plot_global_crater_map(df)
    latitude_density = plot_latitude_density(df)
    plot_diameter_distribution(df)
    plot_hemisphere_comparison(df)

    latitude_density.to_csv(
        BASE_DIR / "data/processed/crater_latitude_density.csv",
        index=False
    )

    print("\nLargest five craters:")
    print(
        df.nlargest(5, "diameter_km")
        .to_string(index=False)
    )

    print("\nCrater density by latitude:")
    print(latitude_density.round(2).to_string(index=False))

    print("\nCrater analysis successfully completed!")


if __name__ == "__main__":
    main()
