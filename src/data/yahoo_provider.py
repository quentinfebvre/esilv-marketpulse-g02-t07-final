"""Acquisition and normalization of market series from Yahoo Finance."""

from __future__ import annotations

from typing import Any

import pandas as pd
import yfinance as yf

TICKER_MAP: dict[str, str] = {
    "CAC40": "^FCHI",
    "BNP": "BNP.PA",
    "GLE": "GLE.PA",
}

REVERSE_TICKER_MAP: dict[str, str] = {v: k for k, v in TICKER_MAP.items()}


def resolve_yahoo_symbol(ticker: str) -> tuple[str, str]:
    """Return (internal_ticker, yahoo_symbol) or raise ValueError if unknown."""
    key = ticker.strip()
    upper_key = key.upper()
    if upper_key in TICKER_MAP:
        return upper_key, TICKER_MAP[upper_key]
    if key in REVERSE_TICKER_MAP:
        return REVERSE_TICKER_MAP[key], key
    if upper_key in REVERSE_TICKER_MAP:
        return REVERSE_TICKER_MAP[upper_key], upper_key
    raise ValueError(
        f"Ticker inconnu : {ticker!r}. Tickers valides : {list(TICKER_MAP.keys())}"
    )


def normalize_history(df: pd.DataFrame, internal_ticker: str) -> list[dict[str, Any]]:
    """Convert a Yahoo Finance OHLCV DataFrame into normalized observation dicts."""
    if df is None or df.empty:
        raise ValueError(
            f"Aucune donnée renvoyée par Yahoo Finance pour {internal_ticker}."
        )

    required_cols = ["Open", "High", "Low", "Close", "Volume"]
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ValueError(
            f"Colonnes manquantes dans les données Yahoo Finance : {missing}"
        )

    cleaned = df[required_cols].dropna(subset=["Close"]).sort_index()
    if cleaned.empty:
        raise ValueError(
            f"Aucune observation valide (Close non nul) pour {internal_ticker}."
        )

    observations: list[dict[str, Any]] = []
    for idx, row in cleaned.iterrows():
        date_str = pd.Timestamp(idx).strftime("%Y-%m-%d")
        observations.append(
            {
                "date": date_str,
                "ticker": internal_ticker,
                "open": float(row["Open"]),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
                "volume": int(row["Volume"]) if pd.notna(row["Volume"]) else 0,
            }
        )
    return observations


def fetch_yahoo_series(
    ticker: str,
    period: str = "1y",
    interval: str = "1d",
) -> list[dict[str, Any]]:
    """Fetch and normalize historical daily observations for a configured ticker."""
    internal_ticker, yahoo_symbol = resolve_yahoo_symbol(ticker)
    try:
        hist = yf.Ticker(yahoo_symbol).history(
            period=period,
            interval=interval,
            auto_adjust=False,
        )
    except Exception as exc:
        raise ValueError(
            f"Erreur lors de la récupération Yahoo Finance pour {internal_ticker} ({yahoo_symbol}) : {exc}"
        ) from exc

    return normalize_history(hist, internal_ticker)


def fetch_all_series(
    period: str = "1y",
    interval: str = "1d",
) -> dict[str, list[dict[str, Any]]]:
    """Fetch and normalize all three project series (CAC40, BNP, GLE)."""
    return {
        internal_ticker: fetch_yahoo_series(
            internal_ticker, period=period, interval=interval
        )
        for internal_ticker in TICKER_MAP
    }
