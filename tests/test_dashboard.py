"""Tests for src/app/dashboard.py on fictitious series (no network, no server)."""

from datetime import date, timedelta

from src.app.dashboard import (
    compute_view,
    create_app,
    create_base_100_figure,
    render_kpis,
    start_date_for,
)


def fake_series(days=400):
    """Three fictitious daily series, weekdays only, ending on 2026-12-30."""
    end = date(2026, 12, 30)
    dates = [
        (end - timedelta(days=offset)).isoformat()
        for offset in range(days, -1, -1)
        if (end - timedelta(days=offset)).weekday() < 5
    ]
    return {
        "CAC40": [
            {"date": d, "ticker": "CAC40", "close": 7000.0 + i}
            for i, d in enumerate(dates)
        ],
        "BNP": [
            {"date": d, "ticker": "BNP", "close": 60.0 + 0.05 * i}
            for i, d in enumerate(dates)
        ],
        "GLE": [
            {"date": d, "ticker": "GLE", "close": 40.0 - 0.01 * i}
            for i, d in enumerate(dates)
        ],
    }


def test_full_year_comparison_has_three_series():
    comparison, error = compute_view(fake_series(), "1Y")

    assert error is None
    assert set(comparison["base_100"]) == {"CAC40", "BNP", "GLE"}
    assert comparison["instruments"] == ["BNP", "GLE"]


def test_period_selector_restricts_dates():
    series = fake_series()

    assert start_date_for(series, "1Y") is None
    assert start_date_for(series, "1M") == "2026-11-30"

    comparison, _ = compute_view(series, "1M")
    assert comparison["start_date"] >= "2026-11-30"
    assert comparison["end_date"] == "2026-12-30"


def test_missing_data_gives_explicit_message():
    series = fake_series()
    series["GLE"] = []

    comparison, error = compute_view(series, "1Y")

    assert comparison is None
    assert "Société Générale" in error


def test_no_data_at_all_gives_explicit_message():
    comparison, error = compute_view(None, "1Y")

    assert comparison is None
    assert "indisponibles" in error


def test_figure_has_three_curves_starting_at_100():
    comparison, _ = compute_view(fake_series(), "3M")

    fig = create_base_100_figure(comparison)

    assert len(fig.data) == 3
    assert all(trace.y[0] == 100.0 for trace in fig.data)


def test_kpis_show_returns_relative_performances_and_period():
    comparison, _ = compute_view(fake_series(), "6M")

    cards = render_kpis(comparison)

    # 3 returns + 2 relative performances + 1 observed period.
    assert len(cards) == 6


def test_app_builds_without_network_when_loader_fails():
    def failing_loader():
        raise ValueError("Yahoo Finance unreachable")

    app = create_app(loader=failing_loader)

    assert app.layout is not None
