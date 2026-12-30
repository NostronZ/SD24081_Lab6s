"""Integrity checks for the supplied Australian rainfall dataset."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_prepared_rainfall_dataset_shape_and_target():
    data = pd.read_csv(ROOT / "data" / "weatherAUS.csv")
    assert data.shape == (145460, 23)
    assert "RainTomorrow" in data.columns
    assert "Month" in data.columns
    assert "Date" not in data.columns
    assert set(data["RainTomorrow"].dropna().unique()) == {"Yes", "No"}
    assert data["Month"].dropna().between(1, 12).all()
