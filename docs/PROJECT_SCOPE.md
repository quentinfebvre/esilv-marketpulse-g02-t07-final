# MarketPulse – Cahier des charges initial (PROJECT_SCOPE)

> Document rédigé avant le développement (jalon M0), relié depuis le README.
> Mis à jour à la release v1.0.0 (Issue #11), puis en v1.0.1 (Issues #18 et #20) : numéros réels des Issues et PR, statut de validation et commandes définitives.

## 1. Équipe et validation

| Élément | Valeur |
|---|---|
| Équipe | g02-t07 |
| Référent | Quentin Febvre |
| Dépôt GitHub | https://github.com/quentinfebvre/esilv-marketpulse-g02-t07-final (public ; nom provisoire, en attente de confirmation de la convention) |
| Membres | Quentin Febvre (`quentinfebvre`), Marine Lalauze (`Marinellz`), Andrea Fortunato (`andreafrt`) |
| Instructeur | Steve Elanga – dépôt public, lien renseigné dans le fichier de suivi partagé en cours |
| Date de rédaction | 28/12/2026 (mises à jour : release v1.0.0 et v1.0.1, 31/12/2026) |
| Validation de l'univers par l'instructeur | **En attente** – demande envoyée par mail le 28/12/2026 ; en attente de retour de l'instructeur |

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
src/data/           acquisition Yahoo Finance et normalisation ; fixtures hors ligne
src/analytics/      alignement, base 100, rendements, performances relatives
src/app/            dashboard Dash (lancé avec python -m src.app.dashboard)
tests/              tests pytest hors ligne (unitaires et intégration)
.github/workflows/  CI GitHub Actions (Ruff + pytest)
requirements.txt    dépendances, versions figées depuis la v1.0.1
pyproject.toml      configuration de pytest
```

## 8. Backlog réalisé

Chaque ligne a suivi le même circuit : Issue, branche dédiée, Pull Request liée (`Closes #…`), relecture par un autre membre, merge après approbation et CI verte.

| Issue | Objet | PR | Développement | Relecture |
|---|---|---|---|---|
| #1 | Initialisation du dépôt, README et cahier des charges | #2 | Quentin | Marine |
| – | Visibilité du dépôt et accès instructeur (PROJECT_SCOPE) | #5 | Quentin | Marine |
| #3 | Acquisition et normalisation Yahoo Finance | #4 | Marine | Quentin (corrections demandées, puis approbation) |
| #7 | Analytics : alignement, base 100, rendements, performances relatives | #12 | Andrea | Marine |
| #8 | Tests de l'analytics | #13 | Andrea | Quentin |
| #10 | Intégration continue (Ruff + pytest) | #14 | Andrea | Marine |
| #6 | Fixtures hors ligne déterministes | #15 | Marine | Andrea (corrections demandées, puis approbation) |
| #9 | Dashboard Dash | #16 | Quentin | Andrea |
| #11 | Documentation finale et release v1.0.0 | #17 | Marine | Quentin (corrections demandées, puis approbation) |
| #18 | v1.0.1 : versions figées et tests d'intégration fixtures → analytics → dashboard | #19 | Quentin | Andrea |
| #20 | Correction et complément du cahier des charges | #21 | Quentin | Marine |
| #22 | Mise à jour des actions CI (Node 24) | #23 | Andrea | Marine |

### Versions

| Tag | Commit | Contenu |
|---|---|---|
| `v1.0.0` | `28a13ed` (merge de la PR #17) | première version complète : acquisition, analytics, dashboard, tests, CI, documentation |
| `v1.0.1` | `8f7cc44` (merge de la PR #19) | versions des dépendances figées ; tests d'intégration reliant fixtures, analytics et dashboard |

## 9. Vérification

```bash
python -m pip install -r requirements.txt
python -m ruff check .
python -m ruff format --check .
python -m pytest -q
python -m src.app.dashboard
```