"""Comparison of two instruments against a benchmark on their common dates.

Input series use the common format produced by ``src.data.yahoo_provider``:
a list of observations, each a dict with at least ``date`` (YYYY-MM-DD),
``ticker`` and ``close`` (float).

This module does no network call, no file loading and no printing.
"""

from __future__ import annotations

from typing import Any

Observation = dict[str, Any]
Series = list[Observation]


def index_by_date(series: Series) -> dict[str, Observation]:
    """Return a dict {date: observation} for fast lookup by date."""
    return {row["date"]: row for row in series}


def filter_from_date(series: Series, start_date: str | None) -> Series:
    """Keep only observations on or after ``start_date`` (YYYY-MM-DD)."""
    if start_date is None:
        return list(series)
    return [row for row in series if row["date"] >= start_date]


def align_series(series_by_ticker: dict[str, Series]) -> dict[str, Series]:
    """Align all series on the dates they have in common, sorted by date.

    A date missing from one series is removed from all of them, so that every
    comparison covers exactly the same trading days.
    """
    if not series_by_ticker:
        raise ValueError("No series to align.")

    indexed = {
        ticker: index_by_date(series) for ticker, series in series_by_ticker.items()
    }
    common_dates = sorted(set.intersection(*(set(index) for index in indexed.values())))

    if len(common_dates) < 2:
        raise ValueError(
            f"At least two common dates are required, found {len(common_dates)}."
        )

    return {
        ticker: [index[date] for date in common_dates]
        for ticker, index in indexed.items()
    }


def calculate_period_return(series: Series) -> float:
    """Return the total return over the series, in percent."""
    if len(series) < 2:
        raise ValueError("At least two observations are required to compute a return.")
    first_close = float(series[0]["close"])
    last_close = float(series[-1]["close"])
    if first_close == 0.0:
        raise ValueError("First close is zero: the return is undefined.")
    return (last_close / first_close - 1.0) * 100.0


def calculate_base_100(series: Series) -> Series:
    """Rescale the series so that its first value equals 100."""
    if not series:
        raise ValueError("Cannot compute base 100 on an empty series.")
    first_close = float(series[0]["close"])
    if first_close == 0.0:
        raise ValueError("First close is zero: base 100 is undefined.")
    return [
        {
            "date": row["date"],
            "ticker": row["ticker"],
            "value": float(row["close"]) / first_close * 100.0,
        }
        for row in series
    ]


def calculate_relative_performance(
    instrument_return: float, benchmark_return: float
) -> float:
    """Return the gap between two returns, in percentage points."""
    return instrument_return - benchmark_return


def build_comparison(
    series_by_ticker: dict[str, Series],
    benchmark: str,
    start_date: str | None = None,
) -> dict[str, Any]:
    """Compare every instrument to the benchmark on their common dates.

    Args:
        series_by_ticker: one series per internal ticker, benchmark included.
        benchmark: internal ticker of the benchmark (for example ``"CAC40"``).
        start_date: optional first date (YYYY-MM-DD) to restrict the period.

    Returns:
        A single dictionary shared by the dashboard and any other display:
        benchmark and instruments, period, number of common dates, returns (%),
        relative performances against the benchmark (percentage points) and
        base 100 series.
    """
    if benchmark not in series_by_ticker:
        raise ValueError(f"Benchmark {benchmark!r} is missing from the series.")
    instruments = [ticker for ticker in series_by_ticker if ticker != benchmark]
    if not instruments:
        raise ValueError("At least one instrument is required besides the benchmark.")

    filtered = {
        ticker: filter_from_date(series, start_date)
        for ticker, series in series_by_ticker.items()
    }
    aligned = align_series(filtered)

    returns = {
        ticker: calculate_period_return(series) for ticker, series in aligned.items()
    }
    relative_performance = {
        ticker: calculate_relative_performance(returns[ticker], returns[benchmark])
        for ticker in instruments
    }
    dates = [row["date"] for row in aligned[benchmark]]

    return {
        "benchmark": benchmark,
        "instruments": instruments,
        "start_date": dates[0],
        "end_date": dates[-1],
        "n_dates": len(dates),
        "returns": returns,
        "relative_performance": relative_performance,
        "base_100": {
            ticker: calculate_base_100(series) for ticker, series in aligned.items()
        },
    }
