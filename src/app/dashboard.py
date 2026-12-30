"""MarketPulse Dash dashboard: BNP Paribas and Société Générale vs the CAC 40.

The dashboard does no financial calculation: every figure comes from
``build_comparison()`` in ``src.analytics.comparison``. Data is fetched once
when the app is created; the period selector only changes which dates are
passed to the analytics.

Run from the repository root:
    python -m src.app.dashboard
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import date, timedelta
from typing import Any

import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

from src.analytics.comparison import build_comparison

BENCHMARK = "CAC40"
LABELS = {
    "CAC40": "CAC 40",
    "BNP": "BNP Paribas",
    "GLE": "Société Générale",
}
COLORS = {
    "CAC40": "#64748b",
    "BNP": "#0f766e",
    "GLE": "#b91c1c",
}
SOURCE = "Yahoo Finance (cours de clôture non ajustés)"
FREQUENCY = "Quotidienne"
CURRENCY = "EUR"

# Period selector: label and number of calendar days back from the last date.
PERIODS = {
    "1M": ("1 mois", 30),
    "3M": ("3 mois", 91),
    "6M": ("6 mois", 182),
    "1Y": ("1 an", None),
}
DEFAULT_PERIOD = "1Y"

SeriesByTicker = dict[str, list[dict[str, Any]]]


def default_loader() -> SeriesByTicker:
    """Fetch the three series from Yahoo Finance (1 year, daily)."""
    from src.data.yahoo_provider import fetch_all_series

    return fetch_all_series(period="1y", interval="1d")


def start_date_for(series_by_ticker: SeriesByTicker, period_key: str) -> str | None:
    """Return the first date (YYYY-MM-DD) of the selected period, or None."""
    days = PERIODS[period_key][1]
    if days is None:
        return None
    last_date = max(row["date"] for row in series_by_ticker[BENCHMARK])
    return (date.fromisoformat(last_date) - timedelta(days=days)).isoformat()


def compute_view(
    series_by_ticker: SeriesByTicker | None, period_key: str
) -> tuple[dict[str, Any] | None, str | None]:
    """Return (comparison, None) or (None, error message) for the period."""
    if not series_by_ticker:
        return None, "Données indisponibles : aucune série n'a pu être chargée."
    missing = [ticker for ticker in LABELS if not series_by_ticker.get(ticker)]
    if missing:
        names = ", ".join(LABELS[ticker] for ticker in missing)
        return None, f"Données incomplètes : série vide ou absente pour {names}."
    try:
        comparison = build_comparison(
            series_by_ticker,
            benchmark=BENCHMARK,
            start_date=start_date_for(series_by_ticker, period_key),
        )
    except ValueError as exc:
        return None, f"Comparaison impossible sur cette période : {exc}"
    return comparison, None


def create_base_100_figure(comparison: dict[str, Any]) -> go.Figure:
    """Three base 100 curves with a reference line at 100."""
    fig = go.Figure()
    order = [comparison["benchmark"], *comparison["instruments"]]
    for ticker in order:
        rows = comparison["base_100"][ticker]
        fig.add_trace(
            go.Scatter(
                x=[row["date"] for row in rows],
                y=[row["value"] for row in rows],
                name=LABELS.get(ticker, ticker),
                mode="lines",
                line={
                    "color": COLORS.get(ticker),
                    "width": 2 if ticker == comparison["benchmark"] else 3,
                },
                hovertemplate="%{x}<br>Base 100 : %{y:.2f}<extra>%{fullData.name}"
                "</extra>",
            )
        )
    fig.add_hline(y=100, line_dash="dot", line_color="#94a3b8")
    fig.update_layout(
        title="Évolution comparée en base 100",
        template="plotly_white",
        margin={"l": 40, "r": 20, "t": 90, "b": 40},
        legend={
            "orientation": "h",
            "x": 1,
            "xanchor": "right",
            "y": 1.12,
            "yanchor": "bottom",
        },
        hovermode="x unified",
        yaxis_title="Base 100",
    )
    # One tick per trading day, no gaps for weekends and holidays.
    fig.update_xaxes(type="category", nticks=12)
    return fig


def kpi_card(label: str, value: str, color: str = "#0f172a") -> html.Div:
    return html.Div(
        [
            html.Div(label, className="kpi-label"),
            html.Div(value, className="kpi-value", style={"color": color}),
        ],
        className="kpi-card",
    )


def render_kpis(comparison: dict[str, Any]) -> list[html.Div]:
    returns = comparison["returns"]
    relative = comparison["relative_performance"]
    cards = [
        kpi_card(
            f"Rendement {LABELS[ticker]}",
            f"{returns[ticker]:+.2f} %",
            COLORS[ticker],
        )
        for ticker in [comparison["benchmark"], *comparison["instruments"]]
    ]
    cards += [
        kpi_card(
            f"{LABELS[ticker]} vs {LABELS[comparison['benchmark']]}",
            f"{relative[ticker]:+.2f} pts",
            "#15803d" if relative[ticker] >= 0 else "#b91c1c",
        )
        for ticker in comparison["instruments"]
    ]
    cards.append(
        kpi_card(
            "Période observée",
            f"{comparison['n_dates']} séances · {comparison['start_date']}"
            f" → {comparison['end_date']}",
        )
    )
    return cards


def render_header() -> html.Div:
    instruments = " et ".join(LABELS[t] for t in LABELS if t != BENCHMARK)
    return html.Div(
        [
            html.H1("MarketPulse"),
            html.P(f"{instruments} face au {LABELS[BENCHMARK]}"),
            html.P(
                f"Source : {SOURCE} · Fréquence : {FREQUENCY} · Devise : {CURRENCY}",
                className="meta",
            ),
        ],
        className="header",
    )


def create_app(
    series_by_ticker: SeriesByTicker | None = None,
    loader: Callable[[], SeriesByTicker] = default_loader,
) -> Dash:
    """Build the Dash app. Data is loaded once, here, not at import time."""
    load_error = None
    if series_by_ticker is None:
        try:
            series_by_ticker = loader()
        except (ValueError, ImportError, OSError) as exc:
            series_by_ticker = None
            load_error = f"Données indisponibles : {exc}"

    app = Dash(__name__, title="MarketPulse")
    app.index_string = app.index_string.replace(
        "</head>", f"<style>{STYLES}</style></head>"
    )
    app.layout = html.Div(
        [
            render_header(),
            html.Div(
                [
                    html.Label("Période d'analyse", htmlFor="period-selector"),
                    dcc.RadioItems(
                        id="period-selector",
                        options=[
                            {"label": label, "value": key}
                            for key, (label, _) in PERIODS.items()
                        ],
                        value=DEFAULT_PERIOD,
                        inline=True,
                    ),
                ],
                className="controls",
            ),
            html.Div(id="error-message"),
            html.Div(id="kpi-container", className="kpis"),
            dcc.Graph(id="base-100-graph"),
        ],
        className="page",
    )

    @app.callback(
        Output("error-message", "children"),
        Output("kpi-container", "children"),
        Output("base-100-graph", "figure"),
        Output("base-100-graph", "style"),
        Input("period-selector", "value"),
    )
    def update_view(period_key: str):
        comparison, error = compute_view(series_by_ticker, period_key)
        error = load_error or error
        if comparison is None:
            return (
                html.Div(error, className="error"),
                [],
                go.Figure(),
                {"display": "none"},
            )
        return None, render_kpis(comparison), create_base_100_figure(comparison), {}

    return app


STYLES = """
.page { font-family: system-ui, sans-serif; max-width: 1200px; margin: 0 auto;
        padding: 24px; color: #0f172a; }
.header h1 { margin: 0; }
.header p { margin: 4px 0; }
.meta { color: #475569; font-size: 14px; }
.controls { display: flex; gap: 16px; align-items: center; margin: 16px 0; }
.kpis { display: flex; flex-wrap: wrap; gap: 12px; margin-bottom: 16px; }
.kpi-card { flex: 1; min-width: 170px; border: 1px solid #cbd5e1;
            border-radius: 10px; padding: 12px 14px; background: #fff; }
.kpi-label { color: #475569; font-size: 13px; }
.kpi-value { font-size: 22px; font-weight: 700; }
.error { border: 1px solid #fca5a5; background: #fef2f2; color: #991b1b;
         padding: 12px 16px; border-radius: 10px; margin-bottom: 16px; }
"""


def main() -> None:
    create_app().run(debug=False, port=8050)


if __name__ == "__main__":
    main()
