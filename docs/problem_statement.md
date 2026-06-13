# Titanic Survival Prediction: Problem Statement

## 1. Plain Language Overview

On April 15, 1912, the RMS Titanic sank after hitting an iceberg in the North Atlantic. Historical totals vary slightly by source, but roughly 2,200 people were aboard and about 710 survived. The disaster became infamous not just for the loss of life, but for how unequally that loss was distributed: first-class passengers, women, and children fared far better than others.

**What we are doing here**: We use passenger records (age, sex, ticket class, fare, family composition) to build a model that predicts which passengers survived. This is *retrospective* pattern learning: we already know the outcomes; we are learning which features correlated with survival so we can understand the data and teach classification modeling.

This is **not** a real-time prediction system. It is a supervised classification problem on tabular data with mixed types, missing values, and mild class imbalance, a near-perfect pedagogical dataset.

## Business Decision Framing

For portfolio review, treat this as a resource-prioritization case study: an operations or risk stakeholder wants to know which records should receive attention first when outcomes are uncertain and resources are limited. In that framing, false negatives are more costly than false positives because they represent real survivor candidates the model missed. The final recommendation therefore cannot be based on accuracy alone; it must consider recall, precision, calibration, grouped validation, and whether the model can be explained to a non-technical stakeholder.

The recommended portfolio model is the enhanced Logistic Regression. It does not have the highest random-CV AUC, but it is explainable and it beats LightGBM under ticket-grouped CV, which is the more honest estimate for unseen ticket groups.

---

## 2. The Dataset

**Source**: `titanic3.xlsx`: the titanic3 dataset (compiled by Thomas Cason from Philip Hind's *Encyclopedia Titanica*; hosted by Frank Harrell at hbiostat.org/data), 1,309 rows, 14 columns.

| Column | Type | Missing | Description |
|---|---|---|---|
| `pclass` | int | 0% | Passenger class: 1 = 1st, 2 = 2nd, 3 = 3rd (proxy for socioeconomic status) |
| `survived` | int | 0% | **Target**: 1 = survived, 0 = died |
| `name` | str | 0% | Full name (contains title: Mr, Mrs, Miss, Master, etc.) |
| `sex` | str | 0% | Sex of passenger |
| `age` | float | 20% | Age in years |
| `sibsp` | int | 0% | Number of siblings / spouses aboard |
| `parch` | int | 0% | Number of parents / children aboard |
| `ticket` | str | 0% | Ticket number (raw IDs near-unique; we extract ticket-group size from it and reuse the IDs for grouped CV) |
| `fare` | float | <1% | Ticket price in 1912 British pounds |
| `cabin` | str | 77.5% | Cabin number |
| `embarked` | str | <1% | Port of embarkation: S = Southampton, C = Cherbourg, Q = Queenstown |
| `boat` | str | 62.9% | **DATA LEAKAGE**: lifeboat number; only assigned to survivors |
| `body` | int | 90.8% | **DATA LEAKAGE**: body recovery ID; only assigned to non-survivors |
| `home.dest` | str | 43% | Home city / travel destination |

> **Critical note on leakage**: `boat` and `body` directly encode the outcome: a model that sees them is effectively seeing the answer. They must be dropped before any modeling step. This is a common trap in real-world datasets and an important teaching moment.

---

## 3. Metrics We Care About

Because this is a binary classification problem (survived = 1, died = 0), we use five metrics. Each is explained in Titanic terms.

### Accuracy
> Of all 1,309 passengers, what fraction did we classify correctly?

**Formula**: (Correct predictions) / (Total passengers)

Accuracy is intuitive but can mislead on imbalanced datasets. If 62% of passengers died, a model that always predicts "died" gets 62% accuracy without learning anything.

### Precision
> Of the passengers we predicted "survived," how many actually did?

**Formula**: TP / (TP + FP)

Low precision means we're sending rescue boats to people who didn't need them (false alarms). In a humanitarian framing, this wastes resources but causes no direct harm.

### Recall (Sensitivity)
> Of passengers who actually survived, what fraction did our model correctly identify?

**Formula**: TP / (TP + FN)

Low recall means we're leaving real survivors out of the lifeboat list. In this context, this is the more consequential error.

### F1 Score
> The harmonic mean of precision and recall.

**Formula**: 2 × (Precision × Recall) / (Precision + Recall)

F1 balances both error types. A model that labels everyone "survived" gets 100% recall but low precision; F1 punishes that. **F1 and AUC are the headline metrics**: F1 guards against the class imbalance, while AUC drives the model comparison and tuning in the notebook. Accuracy is reported but trusted the least.

### AUC-ROC
> How well does the model *rank* survivors above non-survivors across all probability thresholds?

**Value range**: 0.5 (random guessing) to 1.0 (perfect discrimination)

AUC-ROC measures discriminative power independent of threshold choice. It tells you: if you pick a random survivor and a random non-survivor, what is the probability the model scores the survivor higher? AUC = 0.851 (our base Logistic Regression) means the model gets this ranking right 85.1% of the time.

---

## 4. Baselines

Before building any model, we must know what "good" looks like. Three baselines, computed from the actual data:

| Baseline | Strategy | Accuracy | F1 | AUC-ROC |
|---|---|---|---|---|
| Predict all died | Output 0 for every passenger | 61.8% | 0.00 | 0.50 |
| Predict all survived | Output 1 for every passenger | 38.2% | 0.55 | 0.50 |
| **Gender rule** | Predict survived for women, died for men | **78.0%** | **0.70** | **0.76** |

**The gender rule is the real baseline.** A pure domain heuristic, no training required, achieves 78% accuracy. Any trained model that cannot beat this is useless. The gender rule encodes the historical "women and children first" policy.

---

## 5. Success Criteria

Success is measured on three layers: model performance, workflow credibility, and business usefulness.

### Model performance

Calibrated to 5-fold stratified cross-validation on all 1,309 rows.

| Metric | Minimum (pass) | Target (good) | Stretch |
|---|---|---|---|
| Accuracy | > 78% (beat the gender rule) | ≥ 80% | ≥ 83% |
| F1 | ≥ 0.70 | ≥ 0.74 | ≥ 0.78 |
| AUC-ROC | ≥ 0.83 | ≥ 0.845 | ≥ 0.87 |

A model achieving "Target" on all three metrics with standard feature engineering is a solid result. Reaching "Stretch" typically requires more sophisticated feature interactions or ensemble methods.

### Workflow credibility

A polished data science workflow must also show that the score can be trusted:

- leaky post-outcome columns (`boat`, `body`) are identified and removed;
- naive and domain baselines are reported before trained models;
- preprocessing assumptions are stated, especially imputation and fare clipping;
- ticket-grouped CV is used to test whether random CV is optimistic;
- nested CV and leakage-safe pipeline examples are included as production-ready upgrades.

### Business usefulness

A deployable-style recommendation should answer more than "which score is highest":

- which error is more costly for the stakeholder;
- whether the default 0.5 threshold is appropriate;
- whether probabilities are calibrated enough to support ranking or triage;
- whether the model can explain its decisions in stakeholder language;
- what limitations prevent this retrospective analysis from becoming policy.

---

## 6. Known Benchmarks

The Titanic dataset is one of the most studied in data science. Some reference points:

- **Kaggle "Getting Started" leaderboard**: useful context, but not a clean scientific benchmark for this repo. Kaggle uses 891 training rows and a 418-row test file, while we use all 1,309 labeled rows with cross-validation. Public leaderboard scores can also reflect overfitting or external/test-set knowledge, so we do not use a leaderboard "top" as our target.

- **Gender-only model**: 78% accuracy as noted above, the universally-cited baseline for this dataset.

- **Published literature**: Harrell (2015) and similar works use logistic regression on this data and report AUC ≈ 0.83–0.86 depending on feature choices.

- **What's achievable with clean feature engineering**: Logistic Regression and Random Forest both reliably reach 79–81% accuracy and AUC ≈ 0.845–0.856 with the feature set built in the accompanying notebook; a tuned LightGBM reaches AUC 0.864.

### Where We Land

| Model | Accuracy | AUC-ROC | Notes |
|---|---|---|---|
| All-died (naive) | 61.8% | 0.50 | Trivial majority-class baseline |
| Gender rule | 78.0% | 0.76 | Domain heuristic, no training required |
| Our Logistic Regression (base) | 80.6% | 0.851 | 11 features, scaled pipeline |
| **Our Logistic Regression (enhanced)** | **80.5%** | **0.856** | **best explainable model** (interaction features) |
| Our LightGBM (tuned) | 80.9% | 0.864 | best AUC, but a black box |
| Published lit (Harrell 2015) | - | 0.83–0.86 | Academic standard range |
| Kaggle public leaderboard | not used as target | - | Different setup; context only, not a clean benchmark |

**We beat the gender-rule baseline** by +2.5 pp accuracy and +0.096 AUC (enhanced LR). The enhanced LR's AUC of 0.856 sits at the top of the published academic range of 0.83–0.86; LightGBM's 0.864 edges slightly above it; we are on par with the literature.

**Why we do not benchmark against Kaggle top scores**: Kaggle uses a different train/test setup and public leaderboard behavior is not equivalent to a controlled validation design. Our comparison target is therefore the in-repo gender baseline, cross-validated model scores, grouped-CV diagnostics, and published logistic-regression AUC ranges.

---

## 7. Scope and Limitations

- **Retrospective analysis only.** We know all outcomes; this is a learning exercise, not a predictive deployment.
- **Median imputation for missing ages.** 20% of ages are missing. We fill with the dataset median (~28 years). This is a deliberate simplification; other strategies (multiple imputation, age prediction from title) exist and are worth exploring.
- **Mild class imbalance** (62% died, 38% survived). F1 is more informative than accuracy because of this imbalance, but it is not severe enough to require resampling techniques.
- **No test set separation from the outset.** We use all 1,309 rows with 5-fold stratified CV. A more rigorous setup would hold out 20% at the start and never touch it during EDA, feature engineering, or threshold selection.
- **`cabin` is 77.5% missing.** We replace it with a binary `has_cabin` feature. The presence of a cabin number correlates with higher social class and modestly with survival.
