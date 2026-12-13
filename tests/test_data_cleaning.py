import pandas as pd
import pytest

from src.data_cleaning import (
    clean_weather_data,
    flag_temperature_outliers
)


@pytest.fixture
def sample_weather():
    return pd.DataFrame({
        "sol": ["3", "1", "2"],
        "ls": ["10", "8", "9"],
        "min_temp": ["-75", "-70", "--"],
        "max_temp": ["-5", "0", "-2"],
        "pressure": ["800", "810", "805"],
        "min_gts_temp": ["-90", "-85", "-88"],
        "max_gts_temp": ["5", "10", "7"],
        "abs_humidity": ["--", "--", "--"],
        "wind_speed": ["--", "--", "--"],
        "terrestrial_date": [
            "2012-08-09",
            "2012-08-07",
            "2012-08-08"
        ]
    })


def test_numeric_conversion(sample_weather):
    clean = clean_weather_data(sample_weather)

    assert pd.api.types.is_numeric_dtype(
        clean["min_temp"]
    )

    assert pd.api.types.is_numeric_dtype(
        clean["pressure"]
    )


def test_missing_values(sample_weather):
    clean = clean_weather_data(sample_weather)

    assert clean["min_temp"].isna().sum() == 1


def test_chronological_sorting(sample_weather):
    clean = clean_weather_data(sample_weather)

    assert clean["sol"].tolist() == [1, 2, 3]


def test_temperature_range(sample_weather):
    clean = clean_weather_data(sample_weather)

    assert clean.loc[0, "temperature_range"] == 70


def test_date_conversion(sample_weather):
    clean = clean_weather_data(sample_weather)

    assert pd.api.types.is_datetime64_any_dtype(
        clean["terrestrial_date"]
    )


def test_original_data_unchanged(sample_weather):
    original = sample_weather.copy(deep=True)

    clean_weather_data(sample_weather)

    pd.testing.assert_frame_equal(
        sample_weather,
        original
    )


def test_outlier_detection():
    df = pd.DataFrame({
        "sol": range(1, 16),
        "min_temp": [-70.0] * 15
    })

    df.loc[7, "min_temp"] = -100

    result = flag_temperature_outliers(df)

    assert result["min_temp_outlier"].sum() == 1
    assert bool(result.loc[7, "min_temp_outlier"])


def test_normal_readings():
    df = pd.DataFrame({
        "sol": range(1, 16),
        "min_temp": [-70.0] * 15
    })

    result = flag_temperature_outliers(df)

    assert result["min_temp_outlier"].sum() == 0


def test_missing_temperature_not_assessed():
    df = pd.DataFrame({
        "sol": range(1, 16),
        "min_temp": [-70.0] * 15
    })

    df.loc[7, "min_temp"] = float("nan")

    result = flag_temperature_outliers(df)

    assert pd.isna(
        result.loc[7, "min_temp_outlier"]
    )


def test_missing_mission_days():
    df = pd.DataFrame({
        "sol": [1, 2, 3, 4, 30],
        "min_temp": [-70.0] * 5
    })

    result = flag_temperature_outliers(df)

    assert pd.isna(
        result.loc[4, "min_temp_outlier"]
    )


def test_threshold_boundary():
    df = pd.DataFrame({
        "sol": range(1, 16),
        "min_temp": [-70.0] * 15
    })

    df.loc[7, "min_temp"] = -85

    result = flag_temperature_outliers(df)

    assert not bool(
        result.loc[7, "min_temp_outlier"]
    )


def test_duplicate_sol_rejected():
    df = pd.DataFrame({
        "sol": [1, 2, 2, 3],
        "min_temp": [-70, -71, -72, -73]
    })

    with pytest.raises(ValueError):
        flag_temperature_outliers(df)
