# MarketPulse (`esilv-marketpulse-g02-t07-final`)

Tableau de bord financier interactif permettant d'analyser et de comparer l'évolution d'actifs boursiers (**CAC40**, **BNP**, **GLE**) en mode **en ligne** (Yahoo Finance) ou **hors ligne** (jeux de données déterministes fictifs).

## Équipe & Répartition

| Membre | Rôle |
|---|---|
| Quentin Febvre | Dashboard interactif (`src/app/`) |
| Marine Lalauze | Données & fixtures hors ligne (`src/data/`), release `v1.0.0` |
| Andrea Fortunato | Analytics, CI & tests (`src/analytics/`, `tests/`, `.github/`) |

## Architecture du projet

```text
├── src/
│   ├── data/
│   │   ├── yahoo_provider.py      # Récupération des séries OHLCV via yfinance
│   │   └── offline_fixtures.py    # Séries OHLCV déterministes et fictives (CAC40, BNP, GLE)
│   ├── analytics/
│   │   └── comparison.py          # Alignement temporel, normalisation base 100 et métriques comparatives
│   └── app/
│       └── dashboard.py           # Application web interactive Dash / Plotly
├── tests/                         # Tests unitaires et d'intégration (pytest)
├── pyproject.toml                 # Configuration Ruff & Pytest
└── requirements.txt               # Dépendances Python
