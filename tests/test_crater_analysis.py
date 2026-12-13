import pandas as pd
import numpy as np
import pytest

from src.crater_analysis import (
    clean_crater_data,
    MARS_RADIUS_KM
)


@pytest.fixture
def sample_craters():
    return pd.DataFrame({
        "CRATER_ID": ["A", "B", "C", "D", "E", "A"],
        "LATITUDE_CIRCLE_IMAGE": [
            20, -30, 95, 10, -15, 20
        ],
        "LONGITUDE_CIRCLE_IMAGE": [
            350, 45, 50, 20, 90, 350
        ],
        "DIAM_CIRCLE_IMAGE": [
            5, 10, 4, 0.5, None, 5
        ]
    })


def test_invalid_records_removed(sample_craters):
    clean = clean_crater_data(sample_craters)

    assert len(clean) == 2


def test_longitude_normalization(sample_craters):
    clean = clean_crater_data(sample_craters)

    crater = clean[
        clean["crater_id"] == "A"
    ].iloc[0]

    assert crater["longitude"] == -10


def test_latitude_validation(sample_craters):
    clean = clean_crater_data(sample_craters)

    assert clean["latitude"].between(
        -90, 90
    ).all()


def test_minimum_diameter(sample_craters):
    clean = clean_crater_data(sample_craters)

    assert (clean["diameter_km"] >= 1).all()


def test_duplicate_craters_removed(sample_craters):
    clean = clean_crater_data(sample_craters)

    assert clean["crater_id"].is_unique


def test_hemisphere_assignment(sample_craters):
    clean = clean_crater_data(sample_craters)

    northern = clean[
        clean["latitude"] >= 0
    ]

    southern = clean[
        clean["latitude"] < 0
    ]

    assert (
        northern["hemisphere"] == "Northern"
    ).all()

    assert (
        southern["hemisphere"] == "Southern"
    ).all()


def test_latitude_band_surface_area():
    edges = np.arange(-90, 91, 10)

    areas = (
        2 * np.pi * MARS_RADIUS_KM ** 2
        * (
            np.sin(np.radians(edges[1:]))
            - np.sin(np.radians(edges[:-1]))
        )
    )

    total_surface = (
        4 * np.pi * MARS_RADIUS_KM ** 2
    )

    assert np.all(areas > 0)

    assert np.isclose(
        areas.sum(),
        total_surface
    )
