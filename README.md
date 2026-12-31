# MarketPulse – projet final (équipe g02-t07)

Application Python qui compare **BNP Paribas** (`BNP.PA`) et **Société Générale** (`GLE.PA`) à leur indice de référence, le **CAC 40** (`^FCHI`), sur un an de cotations quotidiennes, et restitue les résultats dans un dashboard Dash.

**Question financière :** sur les douze derniers mois, laquelle des deux grandes banques françaises a le mieux performé, et ont-elles fait mieux que le marché parisien ?

- Cahier des charges initial : [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)
- Backlog : [Issues GitHub](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/issues?q=is%3Aissue)

## Équipe

| Membre | GitHub | Contributions principales |
|---|---|---|
| Quentin Febvre (référent) | `quentinfebvre` | initialisation du dépôt (#1), dashboard Dash (#9) |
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