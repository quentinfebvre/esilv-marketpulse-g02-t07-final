from __future__ import annotations

import pytest

from src.data import offline_fixtures
from src.data.offline_fixtures import get_offline_series


def test_docstring_mentions_fictitious() -> None:
    doc = (offline_fixtures.__doc__ or "").lower()
    assert "fictif" in doc or "fictive" in doc or "fictitious" in doc


def test_get_offline_series_default_shape_and_isolation() -> None:
    first = get_offline_series("BNP")
    assert len(first) == 3
    assert {"ticker", "date", "open", "high", "low", "close", "volume"} <= set(
        first[0].keys()
    )
    assert isinstance(first[0]["volume"], int)

    first[0]["close"] = -1.0
    second = get_offline_series("BNP")
    assert second[0]["close"] == 64.5


def test_get_offline_series_unaligned_dates() -> None:
    cac_dates = [row["date"] for row in get_offline_series("CAC40", mode="unaligned")]
    bnp_dates = [row["date"] for row in get_offline_series("BNP", mode="unaligned")]
    gle_dates = [row["date"] for row in get_offline_series("GLE", mode="unaligned")]

    assert cac_dates != bnp_dates
    assert bnp_dates != gle_dates


def test_get_offline_series_empty_and_short() -> None:
    assert get_offline_series("EMPTY", mode="edge") == []
    short_series = get_offline_series("SHORT", mode="edge")
    assert len(short_series) == 1


def test_get_offline_series_invalid_inputs() -> None:
    with pytest.raises(ValueError):
        get_offline_series("AAPL")

    with pytest.raises(ValueError):
        get_offline_series("BNP", mode="unknown")
