"""Tests for src/analytics/comparison.py on small deterministic series.

All series below are fictitious: no network call, no real market data.
"""

import pytest

from src.analytics.comparison import (
    align_series,
    build_comparison,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
)

DATES = ["2026-01-02", "2026-01-05", "2026-01-06"]


def make_series(ticker, closes, dates=DATES):
    return [
        {"date": date, "ticker": ticker, "close": close}
        for date, close in zip(dates, closes)
    ]


def three_aligned_series():
    return {
        "CAC40": make_series("CAC40", [100.0, 102.0, 105.0]),
        "BNP": make_series("BNP", [50.0, 52.0, 55.0]),
        "GLE": make_series("GLE", [20.0, 19.0, 19.0]),
    }


def test_nominal_three_series():
    result = build_comparison(three_aligned_series(), benchmark="CAC40")

    assert result["benchmark"] == "CAC40"
    assert result["instruments"] == ["BNP", "GLE"]
    assert result["n_dates"] == 3
    assert result["start_date"] == "2026-01-02"
    assert result["end_date"] == "2026-01-06"
    assert result["returns"]["CAC40"] == pytest.approx(5.0)
    assert result["returns"]["BNP"] == pytest.approx(10.0)
    assert result["returns"]["GLE"] == pytest.approx(-5.0)
    assert result["relative_performance"]["BNP"] == pytest.approx(5.0)
    assert result["relative_performance"]["GLE"] == pytest.approx(-10.0)


def test_unaligned_dates_are_removed_from_all_series():
    series = three_aligned_series()
    # GLE has no observation on 2026-01-05.
    series["GLE"] = make_series("GLE", [20.0, 19.0], ["2026-01-02", "2026-01-06"])

    aligned = align_series(series)

    for ticker_series in aligned.values():
        assert [row["date"] for row in ticker_series] == ["2026-01-02", "2026-01-06"]


def test_aligned_dates_are_sorted():
    series = three_aligned_series()
    series["BNP"] = list(reversed(series["BNP"]))

    aligned = align_series(series)

    assert [row["date"] for row in aligned["BNP"]] == DATES


def test_less_than_two_common_dates_raises():
    series = {
        "CAC40": make_series("CAC40", [100.0], ["2026-01-02"]),
        "BNP": make_series("BNP", [50.0], ["2026-01-05"]),
    }

    with pytest.raises(ValueError):
        build_comparison(series, benchmark="CAC40")


def test_base_100_starts_at_100():
    base = calculate_base_100(make_series("BNP", [50.0, 52.0, 55.0]))

    assert base[0]["value"] == 100.0
    assert base[-1]["value"] == pytest.approx(110.0)
    assert base[-1]["date"] == "2026-01-06"
    assert base[-1]["ticker"] == "BNP"


def test_period_return():
    assert calculate_period_return(make_series("X", [100.0, 110.0], DATES[:2])) == (
        pytest.approx(10.0)
    )


def test_period_return_with_zero_first_close_raises():
    with pytest.raises(ValueError):
        calculate_period_return(make_series("X", [0.0, 10.0], DATES[:2]))


def test_relative_performance_in_points():
    assert calculate_relative_performance(10.0, 5.0) == pytest.approx(5.0)


def test_start_date_restricts_the_period():
    result = build_comparison(
        three_aligned_series(), benchmark="CAC40", start_date="2026-01-05"
    )

    assert result["n_dates"] == 2
    assert result["start_date"] == "2026-01-05"
    # CAC40 from 102 to 105.
    assert result["returns"]["CAC40"] == pytest.approx((105.0 / 102.0 - 1) * 100)


def test_missing_benchmark_raises():
    with pytest.raises(ValueError):
        build_comparison(three_aligned_series(), benchmark="SP500")
