
import pandas as pd


NUMERIC_COLUMNS = [
    "sol",
    "ls",
    "min_temp",
    "max_temp",
    "pressure",
    "min_gts_temp",
    "max_gts_temp",
    "abs_humidity",
    "wind_speed"
]


def clean_weather_data(df):
    df = df.copy()

    # Replace missing value markers
    df = df.replace("--", pd.NA)

    # Convert strings to numeric values
    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    # Convert Earth dates
    df["terrestrial_date"] = pd.to_datetime(
        df["terrestrial_date"],
        errors="coerce"
    )

    # Sort chronologically
    df = df.sort_values("sol")
    df = df.reset_index(drop=True)

    # Calculate daily temperature range
    df["temperature_range"] = (
        df["max_temp"] - df["min_temp"]
    )

    return df


def print_cleaning_report(raw_df, clean_df):
    print("\nDATA CLEANING REPORT")
    print("=" * 50)

    print(f"Original records: {len(raw_df)}")
    print(f"Processed records: {len(clean_df)}")
    print(f"Removed records: {len(raw_df) - len(clean_df)}")

    print(f"\nFirst sol: {clean_df['sol'].min()}")
    print(f"Last sol: {clean_df['sol'].max()}")

    print("\nMissing values per column:")
    print(clean_df.isna().sum())

    print("\nMissing values in percent:")
    print((clean_df.isna().mean() * 100).round(2))

    print("\nDuplicate sol entries:")
    print(clean_df["sol"].dropna().duplicated().sum())

    print("\nCleaned data types:")
    print(clean_df.dtypes)

    print("\nStatistical overview:")
    print(clean_df[NUMERIC_COLUMNS].describe())


def flag_temperature_outliers(df, window=15, threshold=15):
    df = df.copy()

    if df["sol"].isna().any() or df["sol"].duplicated().any():
        raise ValueError("Invalid or duplicate sol values.")

    # Use mission sols as the time index
    temperatures = df.set_index("sol")["min_temp"]

    # Include missing mission days in the rolling window
    full_range = range(
        int(temperatures.index.min()),
        int(temperatures.index.max()) + 1
    )

    temperatures = temperatures.reindex(full_range)

    # Calculate centered rolling median
    rolling_median = temperatures.rolling(
        window=window,
        center=True,
        min_periods=5
    ).median()

    df["min_temp_rolling_median"] = df["sol"].map(
        rolling_median
    )

    # Calculate absolute deviation
    df["min_temp_deviation"] = (
        df["min_temp"] - df["min_temp_rolling_median"]
    ).abs()

    # Flag suspicious temperature readings
    deviation = df["min_temp_deviation"]

    df["min_temp_outlier"] = (
        deviation.gt(threshold)
        .astype("boolean")
        .where(deviation.notna())
    )

    return df
