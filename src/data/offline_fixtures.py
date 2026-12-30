"""Fixtures hors ligne déterministes et fictives pour les tests MarketPulse.

Toutes les séries OHLCV fournies ici sont des données fictives (synthétiques)
destinées aux tests hors ligne ; elles ne représentent pas des cours de bourse réels.
"""

from __future__ import annotations

from copy import deepcopy

_BASE_SERIES: dict[str, list[dict[str, float | int | str]]] = {
    "CAC40": [
        {
            "date": "2025-01-02",
            "open": 7380.0,
            "high": 7420.0,
            "low": 7360.0,
            "close": 7405.0,
            "volume": 100000,
        },
        {
            "date": "2025-01-03",
            "open": 7405.0,
            "high": 7450.0,
            "low": 7390.0,
            "close": 7435.0,
            "volume": 110000,
        },
        {
            "date": "2025-01-06",
            "open": 7435.0,
            "high": 7460.0,
            "low": 7410.0,
            "close": 7420.0,
            "volume": 105000,
        },
    ],
    "BNP": [
        {
            "date": "2025-01-02",
            "open": 64.0,
            "high": 65.0,
            "low": 63.8,
            "close": 64.5,
            "volume": 200000,
        },
        {
            "date": "2025-01-03",
            "open": 64.5,
            "high": 65.4,
            "low": 64.2,
            "close": 65.1,
            "volume": 210000,
        },
        {
            "date": "2025-01-06",
            "open": 65.1,
            "high": 65.8,
            "low": 64.9,
            "close": 65.5,
            "volume": 195000,
        },
    ],
    "GLE": [
        {
            "date": "2025-01-02",
            "open": 27.0,
            "high": 27.5,
            "low": 26.8,
            "close": 27.3,
            "volume": 150000,
        },
        {
            "date": "2025-01-03",
            "open": 27.3,
            "high": 27.9,
            "low": 27.1,
            "close": 27.7,
            "volume": 160000,
        },
        {
            "date": "2025-01-06",
            "open": 27.7,
            "high": 28.0,
            "low": 27.4,
            "close": 27.6,
            "volume": 145000,
        },
    ],
}

_UNALIGNED_SERIES: dict[str, list[dict[str, float | int | str]]] = {
    "CAC40": deepcopy(_BASE_SERIES["CAC40"]),
    "BNP": [row for row in _BASE_SERIES["BNP"] if row["date"] != "2025-01-03"],
    "GLE": [
        {
            "date": "2025-01-02",
            "open": 27.0,
            "high": 27.5,
            "low": 26.8,
            "close": 27.3,
            "volume": 150000,
        },
        {
            "date": "2025-01-07",
            "open": 27.6,
            "high": 28.2,
            "low": 27.5,
            "close": 28.0,
            "volume": 170000,
        },
    ],
}

_EDGE_SERIES: dict[str, list[dict[str, float | int | str]]] = {
    "EMPTY": [],
    "SHORT": [deepcopy(_BASE_SERIES["BNP"][0])],
}


def get_offline_series(
    symbol: str,
    *,
    mode: str = "default",
) -> list[dict[str, float | int | str]]:
    """Retourne une copie isolée d'une série OHLCV fictive pour ``symbol``.

    Modes disponibles :
    - ``"default"`` : séries alignées pour ``CAC40``, ``BNP`` et ``GLE``.
    - ``"unaligned"`` : dates non alignées entre actifs.
    - ``"edge"`` : cas limites avec série vide (``EMPTY``) ou trop courte (``SHORT``).
    """
    sources = {
        "default": _BASE_SERIES,
        "unaligned": _UNALIGNED_SERIES,
        "edge": _EDGE_SERIES,
    }
    if mode not in sources:
        raise ValueError(f"Unknown offline fixture mode: {mode}")

    series_map = sources[mode]
    if symbol not in series_map:
        raise ValueError(f"Unknown offline fixture symbol: {symbol}")

    rows = deepcopy(series_map[symbol])
    for row in rows:
        row["ticker"] = symbol
    return rows
