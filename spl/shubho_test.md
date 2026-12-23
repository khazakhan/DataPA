# 🌅 SHUBHODAYAM-MANGALAM – fair test (2026-12-22)

15 mangalgames.com jodi charts. Newest **150 results of every chart held out** (2,250 rounds); before each round the history was cut,
the page was run (DataProcessing.py, isolated copies) and each method made 40 numbers. No model saw these charts in training
(Team A + DEEP were built on Sets 1-24 only; the MANGALPUSHPA model held out the same 150 results).

| method (size 40) | passed | rate | z v chance 40% |
|---|---|---|---|
| **Team A** (tools/teamA_model.pkl) | **1119 of 2250** | **49.73%** | **+9.4** |
| DEEP SUPREME-40 | 1041 of 2250 | 46.27% | +6.1 |
| MANGALPUSHPA model (spl_model HGB) | 1011 of 2250 | 44.93% | +4.8 |
| plain frequency (all history) | 946 of 2250 | 42.05% | +2.0 |
| gaps (most overdue 40) | 862 of 2250 | 38.33% | -1.6 |

Team A per half: older 75 rounds 49.9%, newer 75 rounds 49.6%; no chart below 40%.

| chart | Team A | DEEP | MANGALPUSHPA model |
|---|---|---|---|
| Triveni Day | 56.0% | 54.0% | 44.7% |
| Madhyana | 55.3% | 50.7% | 46.0% |
| Mangal Morning | 51.3% | 42.7% | 40.0% |
| Mangal Day | 51.3% | 48.0% | 49.3% |
| Subhodaya | 51.3% | 46.7% | 41.3% |
| Mahalaxmi | 51.3% | 49.3% | 42.0% |
| Sitara Bazar | 50.7% | 50.0% | 42.0% |
| Pushpa | 50.0% | 48.7% | 56.0% |
| Triveni Morning | 50.0% | 48.0% | 46.0% |
| Mangal Night | 49.3% | 42.0% | 46.0% |
| Mangal Bazar | 47.3% | 44.0% | 44.7% |
| Milan Morning | 47.3% | 42.7% | 40.7% |
| Pushpa Day | 45.3% | 42.7% | 50.0% |
| Bahubali | 44.7% | 43.3% | 43.3% |
| Pushpa Night | 44.7% | 41.3% | 42.0% |

Notes: Subhodaya has 9 old results copied (positions 182-190 again at 474-482), far from the test window - kept.
Lucky Ank Starline is a single-digit starline chart (no jodi) - a 40 list does not apply. "Triveni All" is not a chart on the site.
Honest: ~50% means about 7-8 of 15 charts pass on an average day; any single day can be far lower. Never sure hits.

## 🎯 OC 4x4 (OPEN 4 x CLOSE 4 = 16 jodis) – KK-OC4x4RGUN model, frozen (built on Sets 1-24 only)

Same 150 held-out results per chart (2,250). Week cell = row / weekday column of the mangalgames chart.

| | passed | rate |
|---|---|---|
| **OC 4x4 jodi** | **434 of 2250** | **19.29%** (chance 16%, z +4.3) |
| frequency grid (4 most common digits a side, last 150) | 381 | 16.93% |
| OPEN digit in the 4 | | 44.80% (chance 40%) |
| CLOSE digit in the 4 | | 45.07% (chance 40%) |

The same level as on Sets 1-24 (19.22%).

| chart | OC 4x4 | freq grid |
|---|---|---|
| Mahalaxmi | 24.7% | 16.0% |
| Sitara Bazar | 23.3% | 16.0% |
| Pushpa Day | 22.7% | 17.3% |
| Triveni Morning | 22.7% | 20.0% |
| Madhyana | 22.0% | 17.3% |
| Mangal Night | 21.3% | 18.7% |
| Mangal Morning | 20.0% | 16.7% |
| Bahubali | 20.0% | 16.7% |
| Mangal Day | 18.7% | 18.7% |
| Triveni Day | 18.7% | 15.3% |
| Subhodaya | 18.0% | 16.0% |
| Pushpa | 17.3% | 14.7% |
| Pushpa Night | 14.0% | 18.7% |
| Mangal Bazar | 13.3% | 16.0% |
| Milan Morning | 12.7% | 16.0% |

## 🎴 PANNA 12 + 12 (3 most common pannas for each OC 4x4 digit)

15 mangalgames PANEL charts read (tools/mg_panel.py; dated week rows; every panna checked: digits ascending, jodi = digit sums;
the panel jodi must equal the jodi chart on the same date - 2,248 of 2,250 days lined up).

| panna table | OPEN panna in its 12 | CLOSE panna in its 12 |
|---|---|---|
| **Mangal table** (15 Mangal panel charts, only days BEFORE the test window, 25 May 2026) | **9.83%** | **9.12%** |
| each chart's own history (before each day) | 9.30% | 9.07% |
| KK-PANNA 24-chart table (tools/panna_freq.json) | 9.03% (z +7.5) | 8.50% (z +6.4) |
| chance (12 of 220) | 5.45% | 5.45% |

Live: the Mangal table rebuilt from all 15,542 Mangal pannas up to 21 Dec 2026 and FROZEN: spl/mg_panna_freq.json.
The three tables are within noise of each other (about 1 SD); all are well above chance. Never sure hits.

## 🎯 STRONG OC 4x4 – Mangal-trained model (2026-12-23, user: "work for strong OPEN and CLOSE 4x4")

Same 36 history features + rank-average of logistic and boosting as KK-OC4x4RGUN, but trained on the 15 Mangal charts (tools/oc44mg.py,
study tools/oc44mg_study.py). Chart files ending Tue 22 Dec; newest 150 results per chart held out (2,250).

Picked on a VALIDATION window (results 300-151 back, model trained on older data only):

| variant | validation grid |
|---|---|
| current 24-set model | 21.42% |
| frequency 150 | 16.27% |
| **Mangal-trained, 36 features, rank-avg** | **25.60%** ← chosen |
| Mangal, 54 features | 23.11% |
| Mangal, 36 + family (yesterday's 15 charts) | 24.58% |
| Mangal, 54 + family | 24.84% |
| Mangal + current (4-way) | 24.18% |

Then scored ONCE on the newest 150 (TEST):

| method | OC 4x4 grid | open 4 | close 4 |
|---|---|---|---|
| **Mangal-trained model** | **25.20% (z +11.9)** | 50.0% | 50.4% |
| current 24-set model | 19.38% (z +4.4) | 44.8% | 45.1% |
| own-chart frequency 150 | 17.11% | 40.8% | 40.9% |
| own-chart all-history top 4 | 17.11% | 41.2% | 40.6% |
| fixed Mangal-pool top 4 digits | 16.62% | 41.6% | 43.3% |
| chance | 16% | 40% | 40% |

- Leave-one-chart-out (each chart judged by a model trained on the other 14 only): **24.13%** (z +10.5) - not memory of a chart.
- Halves of the test window: 26.0% / 24.4% (current 20.4 / 18.3). New-only hits 335, current-only 204.
- Copy check: 6-result stretches of the test window found in training data: only Pushpa Day 12 + Pushpa Night 14 (copies of Pushpa's early history).
- Per chart new v current: Madhyana 36.0 v 24.0, Subhodaya 35.3 v 18.7, Triveni Day 34.0 v 18.7, Triveni Morning 30.0 v 22.7, Mangal Day 29.3 v 18.7,
  Mahalaxmi 28.7 v 24.7, Pushpa Day 28.0 v 22.7, Bahubali 22.7 v 20.0, Mangal Morning 22.0 v 20.0, Pushpa Night 22.0 v 14.0, Sitara Bazar 20.0 v 23.3,
  Pushpa 19.3 v 17.3, Mangal Night 18.7 v 20.7, Mangal Bazar 18.0 v 12.7, Milan Morning 14.0 v 12.7.
- PANNA 12+12 with the new digits: OPEN 12.01% / CLOSE 10.19% (current digits 10.19 / 9.25), chance 5.45%, 2,248 dated line-ups.
- Last 7 days (16-22 Dec, inside the test window): OC 4x4 19 of 97 with the new model v 9 of 97 with the current one.
- LIVE from the 1 AM mail of 24 Dec 2026. Monthly retrain added to tools/oc44_monthly.sh (restores the old model on failure).
Honest: about 3-4 of 15 charts a day on average; any single day can be 0. Never sure hits.

### 🚀 Booster search (2026-12-23 evening, user: "give the booster") - NONE adopted
Chart files now include 6 results of 23 Dec, so all windows moved by a day (live model on this TEST: 24.36%).
| idea | VAL (300-151 back) | VAL2 (450-301 back) | TEST |
|---|---|---|---|
| live model (baseline) | 24.27% | 19.91% | 24.36% |
| same-day signal: earlier Mangal charts' digits today (site order Subhodaya → … → Mangal Bazar) | 25.20% | 19.91% | – |
| small boosting (100 trees, 5 leaves) | 26.00% | 19.73% | – |
| big boosting (300 trees, 15 leaves) | 25.64% | 21.16% | 24.18% ✗ |
| LR C 0.01 / 0.5 | 24.27 / 24.58% | – | – |
| recent 400 results only | 24.44% | – | – |
| bagged x3 | 24.67% | – | – |
| (earlier) 54 features / family-yesterday features | lower than baseline | – | – |
Only the big boosting gained on both validation windows, and it lost on TEST (72 new-only v 76 base-only hits). The live Mangal model stays unchanged.
