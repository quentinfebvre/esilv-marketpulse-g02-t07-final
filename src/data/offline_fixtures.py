"""Deterministic offline sample series matching the Yahoo Finance schema."""

from __future__ import annotations

from typing import Any

SAMPLE_DATES: list[str] = [
    "2026-01-05",
    "2026-01-06",
    "2026-01-07",
    "2026-01-08",
    "2026-01-09",
    "2026-01-12",
    "2026-01-13",
    "2026-01-14",
    "2026-01-15",
    "2026-01-16",
]

_BASE_SERIES: dict[str, list[tuple[float, float, float, float, int]]] = {
    "CAC40": [
        (7800.0, 7840.0, 7790.0, 7820.0, 62000000),
        (7825.0, 7860.0, 7810.0, 7850.0, 64500000),
        (7855.0, 7880.0, 7830.0, 7840.0, 59800000),
        (7842.0, 7900.0, 7835.0, 7890.0, 67100000),
        (7895.0, 7930.0, 7880.0, 7915.0, 70200000),
        (7910.0, 7940.0, 7870.0, 7885.0, 61000000),
        (7888.0, 7950.0, 7880.0, 7940.0, 65400000),
        (7945.0, 7990.0, 7930.0, 7980.0, 68900000),
        (7975.0, 8010.0, 7950.0, 7960.0, 63200000),
        (7965.0, 8020.0, 7960.0, 8010.0, 71500000),
    ],
    "BNP": [
        (64.00, 64.80, 63.70, 64.50, 2100000),
        (64.60, 65.40, 64.40, 65.10, 2350000),
        (65.00, 65.30, 64.20, 64.40, 1980000),
        (64.50, 66.00, 64.40, 65.80, 2600000),
        (65.90, 66.70, 65.60, 66.40, 2810000),
        (66.20, 66.50, 65.30, 65.50, 2150000),
        (65.60, 67.10, 65.50, 66.90, 2490000),
        (67.00, 67.90, 66.80, 67.60, 2720000),
        (67.50, 68.00, 66.90, 67.10, 2240000),
        (67.20, 68.50, 67.10, 68.20, 2950000),
    ],
    "GLE": [
        (28.00, 28.50, 27.80, 28.30, 3400000),
        (28.35, 28.90, 28.20, 28.75, 3650000),
        (28.70, 28.85, 28.10, 28.25, 3120000),
        (28.30, 29.20, 28.25, 29.05, 3980000),
        (29.10, 29.60, 28.95, 29.40, 4150000),
        (29.30, 29.45, 28.60, 28.75, 3310000),
        (28.80, 29.70, 28.70, 29.55, 3780000),
        (29.60, 30.20, 29.45, 30.00, 4020000),
        (29.90, 30.15, 29.40, 29.60, 3490000),
        (29.65, 30.50, 29.60, 30.35, 4290000),
    ],
}


def get_offline_series(ticker: str) -> list[dict[str, Any]]:
    """Return a deterministic offline OHLCV series for a project ticker."""
    if ticker not in _BASE_SERIES:
        raise ValueError(f"Unsupported offline fixture ticker: {ticker}")

    rows: list[dict[str, Any]] = []
    for date_str, (open_px, high_px, low_px, close_px, vol) in zip(
        SAMPLE_DATES, _BASE_SERIES[ticker], strict=True
    ):
        rows.append(
            {
                "date": date_str,
                "ticker": ticker,
                "open": float(open_px),
                "high": float(high_px),
                "low": float(low_px),
                "close": float(close_px),
                "volume": int(vol),
            }
        )
    return rows


def get_all_offline_series() -> dict[str, list[dict[str, Any]]]:
    """Return deterministic offline OHLCV series for CAC40, BNP and GLE."""
    return {ticker: get_offline_series(ticker) for ticker in _BASE_SERIES}
