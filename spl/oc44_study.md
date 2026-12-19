# OC 4x4 study (OPEN 4 x CLOSE 4 = 16 numbers, chance 16%)

DAY-24 charts, 56722 rounds, built 2026-12-19 21:10

## A: learn sets 1-12 -> judge sets 13-24

| method | chosen on learn | learn grid | JUDGE grid | judge OPEN 4 | judge CLOSE 4 | judge rounds | z |
|---|---|---|---|---|---|---|---|
| single -rk_step | rank 1 | 16.99% | 16.81% | 41.4% | 40.6% | 26734 | 3.61 |
| single +step_all | rank 2 | 16.95% | 16.74% | 41.3% | 40.7% | 26734 | 3.30 |
| single +frall | rank 3 | 16.89% | 16.50% | 40.3% | 40.7% | 26734 | 2.24 |
| live-style step order (step_all) | fixed | 16.95% | 16.74% | 41.3% | 40.7% | 26734 | 3.30 |
| ML ranker (gradient boosting, all 36 features) | trained on learn | 21.55% | **18.47%** | 43.4% | 42.1% | 26734 | 11.02 |

## B: learn sets 13-24 -> judge sets 1-12

| method | chosen on learn | learn grid | JUDGE grid | judge OPEN 4 | judge CLOSE 4 | judge rounds | z |
|---|---|---|---|---|---|---|---|
| single +step_cond | rank 1 | 17.37% | 16.86% | 41.8% | 40.5% | 29988 | 4.06 |
| single -rk_mk1 | rank 2 | 16.82% | 16.67% | 41.4% | 40.5% | 29988 | 3.18 |
| single -rk_step | rank 3 | 16.81% | 16.99% | 42.2% | 40.5% | 29988 | 4.69 |
| live-style step order (step_all) | fixed | 16.74% | 16.95% | 42.1% | 40.5% | 29988 | 4.47 |
| ML ranker (gradient boosting, all 36 features) | trained on learn | 23.08% | **18.49%** | 43.6% | 42.7% | 29988 | 11.78 |

## C: learn first 75% (all sets) -> judge last 25%

| method | chosen on learn | learn grid | JUDGE grid | judge OPEN 4 | judge CLOSE 4 | judge rounds | z |
|---|---|---|---|---|---|---|---|
| single -rk_step | rank 1 | 16.85% | 17.09% | 41.7% | 40.6% | 14532 | 3.57 |
| single +step_cond | rank 2 | 16.82% | 17.93% | 43.0% | 41.0% | 14532 | 6.33 |
| single +step_all | rank 3 | 16.78% | 17.05% | 41.6% | 40.5% | 14532 | 3.44 |
| live-style step order (step_all) | fixed | 16.78% | 17.05% | 41.6% | 40.5% | 14532 | 3.44 |
| ML ranker (gradient boosting, all 36 features) | trained on learn | 22.01% | **19.23%** | 43.9% | 42.6% | 14532 | 10.61 |

