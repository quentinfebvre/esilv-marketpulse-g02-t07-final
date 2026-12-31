"""Integration tests: Marine's offline fixtures (#6) through the analytics (#7)
and the dashboard view (#9), without any network call."""

import pytest

from src.analytics.comparison import build_comparison
from src.app.dashboard import compute_view
from src.data.offline_fixtures import get_offline_series

TICKERS = ["CAC40", "BNP", "GLE"]


def fixtures(mode="default"):
    return {ticker: get_offline_series(ticker, mode=mode) for ticker in TICKERS}


def common_dates(series):
    date_sets = [{row["date"] for row in rows} for rows in series.values()]
    return set.intersection(*date_sets)


def test_aligned_fixtures_go_through_the_analytics():
    series = fixtures()

    result = build_comparison(series, benchmark="CAC40")

    assert result["n_dates"] == len(common_dates(series))
    assert result["instruments"] == ["BNP", "GLE"]
    for ticker in TICKERS:
        first = series[ticker][0]["close"]
        last = series[ticker][-1]["close"]
        assert result["returns"][ticker] == pytest.approx((last / first - 1) * 100)
        assert result["base_100"][ticker][0]["value"] == pytest.approx(100.0)
    assert result["relative_performance"]["BNP"] == pytest.approx(
        result["returns"]["BNP"] - result["returns"]["CAC40"]
    )


def test_unaligned_fixtures_are_refused():
    # CAC40, BNP and GLE share a single date in this dataset.
    with pytest.raises(ValueError):
        build_comparison(fixtures(mode="unaligned"), benchmark="CAC40")


def test_dashboard_view_works_on_fixtures():
    comparison, error = compute_view(fixtures(), "1Y")

    assert error is None
    assert comparison["n_dates"] >= 2


def test_dashboard_view_explains_unaligned_fixtures():
    comparison, error = compute_view(fixtures(mode="unaligned"), "1Y")

    assert comparison is None
    assert "Comparaison impossible" in error
