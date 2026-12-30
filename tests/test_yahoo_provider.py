import pandas as pd
import pytest

from src.data import yahoo_provider


def test_resolve_yahoo_symbol_valid() -> None:
    assert yahoo_provider.resolve_yahoo_symbol("CAC40") == ("CAC40", "^FCHI")
    assert yahoo_provider.resolve_yahoo_symbol("bnp") == ("BNP", "BNP.PA")
    assert yahoo_provider.resolve_yahoo_symbol("GLE.PA") == ("GLE", "GLE.PA")


def test_resolve_yahoo_symbol_unknown() -> None:
    with pytest.raises(ValueError):
        yahoo_provider.resolve_yahoo_symbol("AAPL")


def test_normalize_history_schema_and_types() -> None:
    index = pd.to_datetime(["2026-01-06", "2026-01-05"])
    df = pd.DataFrame(
        {
            "Open": [58.0, 57.5],
            "High": [59.0, 58.2],
            "Low": [57.8, 57.0],
            "Close": [58.5, 58.0],
            "Volume": [1200000, 1100000],
        },
        index=index,
    )

    obs = yahoo_provider.normalize_history(df, "BNP")
    assert len(obs) == 2
    assert obs[0]["date"] == "2026-01-05"
    assert obs[0]["ticker"] == "BNP"
    assert isinstance(obs[0]["open"], float)
    assert isinstance(obs[0]["high"], float)
    assert isinstance(obs[0]["low"], float)
    assert isinstance(obs[0]["close"], float)
    assert isinstance(obs[0]["volume"], int)
    assert obs[0]["close"] == 58.0


def test_fetch_yahoo_series_empty_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeTicker:
        def __init__(self, symbol: str) -> None:
            self.symbol = symbol

        def history(
            self, period: str, interval: str, auto_adjust: bool
        ) -> pd.DataFrame:
            return pd.DataFrame()

    monkeypatch.setattr(yahoo_provider.yf, "Ticker", FakeTicker)
    with pytest.raises(ValueError):
        yahoo_provider.fetch_yahoo_series("BNP")
