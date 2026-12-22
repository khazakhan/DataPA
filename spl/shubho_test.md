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
