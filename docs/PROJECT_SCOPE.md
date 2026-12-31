# MarketPulse – Cahier des charges initial (PROJECT_SCOPE)

> Document rédigé avant le développement (jalon M0), relié depuis le README.
> Mis à jour à la release (Issue #11) : numéros réels des Issues et PR, commandes définitives.

## 1. Équipe et validation

| Élément | Valeur |
|---|---|
| Équipe | g02-t07 |
| Référent | Quentin Febvre |
| Dépôt GitHub | https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final (public ; nom provisoire, en attente de confirmation de la convention) |
| Membres | Quentin Febvre (`quentinfebvre`), Marine Lalauze (`Marinellz`), Andrea Fortunato (`andreafrt`) |
| Instructeur | Steve Elanga – dépôt public, lien renseigné dans le fichier de suivi partagé en cours |
| Date de rédaction | 28/12/2026 (mise à jour à la release : 31/12/2026) |
| Validation de l'univers par l'instructeur | Demande de validation envoyée par mail le 28/12/2026 ; en attente de retour de l'instructeur. |

### Rôles

| Membre | Développe | Relit |
|---|---|---|
| Quentin Febvre | Dashboard Dash (`src/app/`) | Couche de données |
| Marine Lalauze | Couche de données (`src/data/`, fixtures) | Analytics |
| Andrea Fortunato | Analytics et tests (`src/analytics/`, `tests/`) | Dashboard |

La répartition réelle de chaque Issue (développement et relecture) figure dans le backlog, section 8.

## 2. Question financière et public visé

**Question :** sur les douze derniers mois, laquelle des deux grandes banques françaises, BNP Paribas ou Société Générale, a le mieux performé, et ont-elles fait mieux que le marché parisien dans son ensemble (CAC 40) ?

**Public visé :** un étudiant ou un investisseur particulier qui veut comparer rapidement deux valeurs bancaires à leur indice de référence, sans outil professionnel.

## 3. Univers d'instruments

| Rôle | Nom | Yahoo Finance | Bloomberg | Place de cotation | Devise |
|---|---|---|---|---|---|
| Indice de référence | CAC 40 | `^FCHI` | `CAC Index` | Euronext Paris | EUR (points) |
| Instrument A | BNP Paribas | `BNP.PA` | `BNP FP Equity` | Euronext Paris | EUR |
| Instrument B | Société Générale | `GLE.PA` | `GLE FP Equity` | Euronext Paris | EUR |

**Justification :**
- les deux banques sont membres du CAC 40 : le lien avec l'indice est direct ;
- même secteur (banque universelle) : la comparaison A/B a un sens économique ;
- même place de cotation : calendrier commun, alignement des dates simplifié.

**Source :** Yahoo Finance via la bibliothèque `yfinance` (source accessible proposée par le cadrage). Bloomberg n'est pas utilisé : son accès dépend des droits et licences de l'école et n'est pas disponible depuis Codespaces.

## 4. Données : période, fréquence et hypothèses

| Paramètre | Choix |
|---|---|
| Période | 1 an glissant (`period="1y"`) |
| Fréquence | quotidienne (`interval="1d"`) |
| Champ de prix | cours de clôture (`Close`) pour les trois séries |
| Format interne | `date` (AAAA-MM-JJ), `ticker`, `open`, `high`, `low`, `close` (float), `volume` (int) |

**Hypothèse d'ajustement :** le CAC 40 est un indice de prix, qui ne réinvestit pas les dividendes. Pour comparer des grandeurs homogènes, on utilise les cours de clôture non ajustés pour les trois séries. Limite assumée : la performance des deux banques, qui versent des dividendes élevés, est sous-estimée par rapport à un rendement total.

**Jours non cotés et dates manquantes :**
- les week-ends et jours fériés d'Euronext ne sont pas des observations : ils sont absents des séries, sans interpolation ;
- les trois séries sont alignées sur l'intersection de leurs dates ; une date absente d'une série est retirée des trois ;
- si moins de deux dates communes subsistent, l'analyse est refusée avec une erreur explicite.

**Disponibilité :** si Yahoo Finance ne renvoie aucune donnée pour un symbole, l'application affiche un message clair au lieu d'un résultat faux. Les tests et la CI utilisent des **fixtures hors ligne** (séries fictives déterministes), qui ne sont jamais présentées comme des données réelles.

## 5. Indicateurs (KPI)

Calculés sur les dates communes :
- **rendement sur la période** de chaque série, en % : `(dernier cours / premier cours − 1) × 100` ;
- **série base 100** : `(cours à la date t / premier cours) × 100` ;
- **performance relative** de chaque banque face au CAC 40, en points de % : `rendement instrument − rendement indice` ;
- **écart entre les deux banques**, en points de %.

Indicateurs facultatifs envisagés si le temps le permet : volatilité annualisée, drawdown maximal.

## 6. Dashboard Dash prévu

Une page unique :
1. **En-tête** : indice, deux instruments, source des données, période, fréquence, devise ;
2. **Cartes KPI** : rendement de BNP Paribas, de Société Générale et du CAC 40 ; performance relative de chaque banque face à l'indice ;
3. **Graphique base 100** avec les trois courbes et une ligne de référence à 100 ;
4. **Contrôle interactif** : sélection de la période d'analyse (par exemple 1 mois, 3 mois, 6 mois, 1 an) ;
5. **Messages d'erreur** explicites si une série est incomplète ou indisponible.

Le dashboard ne fait aucun calcul financier : il affiche uniquement le résultat produit par la couche analytics.

## 7. Architecture

```text
src/data/        acquisition Yahoo Finance et normalisation
src/analytics/   alignement, base 100, rendements, performances relatives
src/app/         dashboard Dash
tests/           tests pytest sur fixtures hors ligne
scripts/         scripts de lancement
.github/workflows/  CI GitHub Actions (Ruff + pytest)
```

Principe : acquérir une fois, normaliser une fois, calculer une fois, afficher plusieurs fois.

## 8. Backlog

Chaque Issue précise l'objectif, les critères d'acceptation, le développeur et le relecteur. Chaque PR est liée à son Issue (`Closes #…`) et a été relue par un autre membre avant le merge.

| Issue | Sujet | PR | Développement | Relecture |
|---|---|---|---|---|
| [#1](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/issues/1) | Initialisation : structure, README, `requirements.txt`, PROJECT_SCOPE | [#2](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/pull/2), [#5](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/pull/5) | Quentin Febvre | Marine Lalauze |
| [#3](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/issues/3) | Acquisition et normalisation Yahoo Finance des trois séries | [#4](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/pull/4) | Marine Lalauze | Quentin Febvre |
| [#6](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/issues/6) | Fixtures hors ligne fictives (nominal, dates non alignées, série vide ou courte) | [#15](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/pull/15) | Marine Lalauze | Andrea Fortunato |
| [#7](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/issues/7) | Analytics : alignement, base 100, rendements, performances relatives | [#12](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/pull/12) | Andrea Fortunato | Marine Lalauze |
| [#8](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/issues/8) | Tests pytest de l'analytics | [#13](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/pull/13) | Andrea Fortunato | Quentin Febvre |
| [#9](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/issues/9) | Dashboard Dash : trois courbes, KPI, sélection de période, messages d'erreur | [#16](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/pull/16) | Quentin Febvre | Andrea Fortunato |
| [#10](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/issues/10) | CI GitHub Actions : Ruff et pytest | [#14](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/pull/14) | Andrea Fortunato | Marine Lalauze |
| [#11](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/issues/11) | Release : README final, clone propre, tag `v1.0.0` | [#17](https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final/pull/17) | Marine Lalauze | Quentin Febvre |

## 9. Lancement et tests

Les commandes définitives sont détaillées dans le [README](../README.md) :

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m src.app.dashboard
```

## 10. Risques, dépendances et exclusions

**Risques et dépendances :**
- Yahoo Finance est un service externe non garanti : indisponibilité ou changement de format possibles ; atténuation par les messages d'erreur et les fixtures ;
- les cours non ajustés ignorent les dividendes (voir section 4) ;
- la composition du CAC 40 peut évoluer ; elle sera revérifiée à la remise.

**Exclusions explicites :**
- pas de données Bloomberg LIVE ;
- pas de déploiement en ligne ni de conteneurisation ;
- pas de conseil en investissement : l'application décrit des performances passées.
