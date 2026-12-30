"""Offline unit tests for deterministic sample fixtures."""

import pytest

from src.data.offline_fixtures import (
    SAMPLE_DATES,
    get_all_offline_series,
    get_offline_series,
)

EXPECTED_KEYS = {"date", "ticker", "open", "high", "low", "close", "volume"}


def test_get_all_offline_series_structure() -> None:
    dataset = get_all_offline_series()
    assert set(dataset.keys()) == {"CAC40", "BNP", "GLE"}

    for ticker, rows in dataset.items():
        assert len(rows) == len(SAMPLE_DATES)
        for row in rows:
            assert set(row.keys()) == EXPECTED_KEYS
            assert row["ticker"] == ticker
            assert isinstance(row["date"], str)
            assert isinstance(row["close"], float)
            assert isinstance(row["volume"], int)


def test_get_offline_series_is_deterministic_and_isolated() -> None:
    first_call = get_offline_series("BNP")
    first_call[0]["close"] = -1.0

    second_call = get_offline_series("BNP")
    assert second_call[0]["close"] == 64.50


def test_get_offline_series_invalid_ticker_raises() -> None:
    with pytest.raises(ValueError):
        get_offline_series("AAPL")
