"""Unit tests for Mini Product Analytics."""

import pandas as pd
import pytest

from main import KEEP_COLUMNS, REQUIRED_COLUMNS, DataCleaner


class TestPriceRange:
    """Tests for price_range classification logic."""

    def test_low_price(self):
        assert DataCleaner.assign_price_range(25.0) == "Low"

    def test_medium_price(self):
        assert DataCleaner.assign_price_range(50.0) == "Medium"
        assert DataCleaner.assign_price_range(150.0) == "Medium"

    def test_high_price(self):
        assert DataCleaner.assign_price_range(151.0) == "High"


class TestDataCleaner:
    """Tests for data cleaning and transformation."""

    @pytest.fixture
    def sample_products(self):
        return [
            {
                "id": 1,
                "title": "Test Product",
                "price": 29.99,
                "category": "electronics",
                "rating": {"rate": 4.5, "count": 100},
            },
            {
                "id": 2,
                "title": "Another Product",
                "price": 120.0,
                "category": "jewelery",
                "rating": {"rate": 3.8, "count": 50},
            },
        ]

    def test_required_columns_present(self, sample_products):
        df = DataCleaner().clean(sample_products)
        for column in REQUIRED_COLUMNS:
            assert column in df.columns

    def test_no_missing_values(self, sample_products):
        df = DataCleaner().clean(sample_products)
        assert df[KEEP_COLUMNS].isna().sum().sum() == 0

    def test_price_range_added(self, sample_products):
        df = DataCleaner().clean(sample_products)
        assert df.loc[df["id"] == 1, "price_range"].iloc[0] == "Low"
        assert df.loc[df["id"] == 2, "price_range"].iloc[0] == "Medium"
