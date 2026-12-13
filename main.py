from pathlib import Path

import requests
import pandas as pd

from src.data_cleaning import (
    clean_weather_data,
    print_cleaning_report,
    flag_temperature_outliers
)


WEATHER_URL = (
    "https://mars.nasa.gov/rss/api/"
    "?feed=weather&category=msl&feedtype=json"
)

BASE_DIR = Path(__file__).resolve().parent


def fetch_weather_data():
    response = requests.get(WEATHER_URL, timeout=30)
    response.raise_for_status()

    data = response.json()

    return pd.DataFrame(data["soles"])


def main():
    print("MARS DATA EXPLORER")
    print("=" * 50)

    # Fetch NASA weather data
    raw_df = fetch_weather_data()

    print(f"Downloaded {len(raw_df)} records.")

    # Save original data
    raw_df.to_csv(
        BASE_DIR / "data/raw/mars_weather_raw.csv",
        index=False
    )

    # Clean data
    clean_df = clean_weather_data(raw_df)

    # Detect temperature outliers
    clean_df = flag_temperature_outliers(clean_df)

    # Print cleaning report
    print_cleaning_report(raw_df, clean_df)

    # Calculate missing mission days
    expected_sols = (
        clean_df["sol"].max()
        - clean_df["sol"].min() + 1
    )

    missing_sols = expected_sols - clean_df["sol"].nunique()

    print(f"\nMissing mission sols: {missing_sols}")

    # Remove completely empty columns
    empty_columns = clean_df.columns[
        clean_df.isna().all()
    ].tolist()

    clean_df = clean_df.drop(columns=empty_columns)

    print(f"Removed empty columns: {empty_columns}")

    # Outlier report
    outliers = clean_df[
        clean_df["min_temp_outlier"].fillna(False)
    ]

    assessed = clean_df["min_temp_outlier"].notna().sum()

    print("\nOUTLIER DETECTION REPORT")
    print("=" * 50)

    print(f"Assessed records: {assessed}")
    print(f"Suspicious readings: {len(outliers)}")
    print(f"Unassessed records: {len(clean_df) - assessed}")

    if assessed > 0:
        print(
            f"Outlier percentage: "
            f"{len(outliers) / assessed * 100:.2f}%"
        )

    print("\nSuspicious temperature readings:")

    print(
        outliers[[
            "sol",
            "terrestrial_date",
            "min_temp",
            "min_temp_rolling_median",
            "min_temp_deviation"
        ]].to_string(index=False)
    )

    # Save suspicious readings separately
    outliers.to_csv(
        BASE_DIR / "data/processed/mars_weather_outliers.csv",
        index=False
    )

    # Save processed data
    clean_df.to_csv(
        BASE_DIR / "data/processed/mars_weather_clean.csv",
        index=False
    )

    print("\nData successfully saved!")


if __name__ == "__main__":
    main()
