# MarketPulse – projet final (équipe g02-t07)

Application Python qui compare **BNP Paribas** (`BNP.PA`) et **Société Générale** (`GLE.PA`) à leur indice de référence, le **CAC 40** (`^FCHI`), sur un an de cotations quotidiennes, et restitue les résultats dans un dashboard Dash.

**Question financière :** sur les douze derniers mois, laquelle des deux grandes banques françaises a le mieux performé, et ont-elles fait mieux que le marché parisien ?

- Cahier des charges initial : [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)
- Backlog : [Issues GitHub](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/issues?q=is%3Aissue)

## Équipe

| Membre | GitHub | Contributions principales |
|---|---|---|
| Quentin Febvre (référent) | `quentinfebvre` | initialisation du dépôt (#1), dashboard Dash (#9), version v1.0.1 (#18) |
| Marine Lalauze | `Marinellz` | acquisition Yahoo Finance (#3), fixtures hors ligne (#6), release (#11) |
| Andrea Fortunato | `andreafrt` | analytics (#7), tests (#8), intégration continue (#10) |

Chaque fonctionnalité a suivi le même circuit : Issue, branche dédiée, Pull Request liée (`Closes #…`), relecture par un autre membre, puis merge. Le détail (PR, développeur, relecteur) est dans la section 8 de [PROJECT_SCOPE](docs/PROJECT_SCOPE.md).

## Prérequis

- Python 3.12 ou plus récent
- un terminal Linux, macOS ou GitHub Codespaces
- une connexion Internet pour le dashboard (données Yahoo Finance) ; les tests, eux, fonctionnent hors ligne

## Installation

Depuis un clone propre du dépôt :

```bash
git clone https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final.git
cd esilv-marketpulse-g02-t07-final
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Le dossier `.venv` est ignoré par Git.

Les versions des dépendances sont figées dans requirements.txt (depuis la v1.0.1) : l'installation est identique sur toutes les machines et dans la CI.

## Lancer le dashboard

```bash
python -m src.app.dashboard
```

Puis ouvrir http://127.0.0.1:8050 (dans Codespaces : onglet **Ports**, ligne 8050, icône globe). Arrêter le serveur avec `Ctrl+C`.

Le dashboard affiche :
- l'univers comparé, la source, la fréquence et la devise ;
- le rendement de chaque série et la performance relative de chaque banque face au CAC 40, en points de pourcentage ;
- le graphique des trois séries en base 100, avec une ligne de référence à 100 ;
- un sélecteur de période (1 mois, 3 mois, 6 mois, 1 an) ;
- un message explicite si les données sont indisponibles ou incomplètes.

## Tests et qualité

```bash
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
```

Les tests utilisent uniquement des données fictives et déterministes (aucun appel réseau). Ils couvrent l'acquisition (avec un faux fournisseur), les fixtures, l'alignement des dates, la base 100, les rendements, les performances relatives et le dashboard.  Des tests d'intégration vérifient aussi l'enchaînement complet fixtures → analytics → dashboard.

La CI GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)) exécute ces mêmes contrôles à chaque Pull Request vers `main` et à chaque push sur `main`.

## Architecture

```text
src/data/yahoo_provider.py     acquisition Yahoo Finance et normalisation des séries
src/data/offline_fixtures.py   séries fictives hors ligne pour les tests
src/analytics/comparison.py    alignement, base 100, rendements, performances relatives
src/app/dashboard.py           dashboard Dash (affichage uniquement)
tests/                         tests pytest hors ligne
docs/PROJECT_SCOPE.md          cahier des charges initial
```

Principe : acquérir une fois, normaliser une fois, calculer une fois, afficher plusieurs fois. Le dashboard ne fait aucun calcul financier : il affiche le résultat de `build_comparison()`.

## Données et hypothèses

- **Source :** Yahoo Finance, via la bibliothèque `yfinance`. Bloomberg n'est pas utilisé (accès non disponible depuis Codespaces).
- **Période et fréquence :** un an glissant, données quotidiennes. Les résultats changent donc selon la date d'exécution.
- **Champ de prix :** cours de clôture non ajustés (`Close`) pour les trois séries, cohérents avec le CAC 40, qui est un indice de prix.
- **Jours non cotés :** les week-ends et jours fériés ne sont pas des observations ; les trois séries sont alignées sur leurs dates communes.
- **Formules :** rendement = (dernier cours / premier cours − 1) × 100 ; base 100 = cours / premier cours × 100 ; performance relative = rendement de l'instrument − rendement de l'indice.

Exemple de résultat (exécution du 30/12/2026, 257 séances du 2025-12-30 au 2026-12-30) : CAC 40 +2,90 %, BNP Paribas +19,64 % (+16,74 points), Société Générale +2,72 % (−0,18 point).

## Limites connues

- Les cours non ajustés ignorent les dividendes : la performance des deux banques, qui versent des dividendes élevés, est sous-estimée par rapport à un rendement total.
- Yahoo Finance est un service externe non garanti : en cas d'indisponibilité, le dashboard affiche un message d'erreur au lieu de résultats.
- Les fixtures sont fictives : elles servent aux tests et ne doivent pas être présentées comme des données de marché.
- L'application décrit des performances passées et ne constitue pas un conseil en investissement.