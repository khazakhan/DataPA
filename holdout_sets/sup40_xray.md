## 1. Rank bands (chance 5 per 100 for a band of 5)

| ranks | results caught | per number | vs chance |
|---|---|---|---|
| 1-5 | 6.39% | 1.278% | 1.28x |
| 6-10 | 5.71% | 1.143% | 1.14x |
| 11-15 | 5.63% | 1.126% | 1.13x |
| 16-20 | 5.66% | 1.131% | 1.13x |
| 21-25 | 5.40% | 1.080% | 1.08x |
| 26-30 | 5.28% | 1.057% | 1.06x |
| 31-35 | 5.36% | 1.073% | 1.07x |
| 36-40 | 5.28% | 1.055% | 1.06x |
| 41-60 | 20.15% | 1.007% | 1.01x |
| 61-80 | 19.08% | 0.954% | 0.95x |
| 81-100 | 16.05% | 0.803% | 0.80x |

## 2. Per set (randomness: tests below p 0.01 of 6, from tools/randomness_tests.py)

| set | rate | edge vs 40% | results |
|---|---|---|---|
| 01 | 47.5% | +7.5 | 1262 |
| 02 | 47.3% | +7.3 | 3015 |
| 03 | 44.0% | +4.0 | 1261 |
| 04 | 46.4% | +6.4 | 1917 |
| 05 | 44.5% | +4.5 | 2849 |
| 06 | 44.4% | +4.4 | 3009 |
| 07 | 46.4% | +6.4 | 1257 |
| 08 | 43.7% | +3.7 | 2380 |
| 09 | 43.6% | +3.6 | 3993 |
| 10 | 46.9% | +6.9 | 1279 |
| 11 | 42.7% | +2.7 | 3271 |
| 12 | 43.6% | +3.6 | 4056 |
| 13 | 46.3% | +6.3 | 1922 |
| 14 | 45.3% | +5.3 | 2693 |
| 15 | 43.4% | +3.4 | 2553 |
| 16 | 50.3% | +10.3 | 1252 |
| 17 | 43.7% | +3.7 | 3255 |
| 18 | 46.0% | +6.0 | 2367 |
| 19 | 43.0% | +3.0 | 2237 |
| 20 | 42.8% | +2.8 | 2526 |
| 21 | 42.5% | +2.5 | 1850 |
| 22 | 47.3% | +7.3 | 846 |
| 23 | 45.2% | +5.2 | 2571 |
| 24 | 47.0% | +7.0 | 1088 |

## 3. Conditions

| condition | group | rounds | SUPREME-40 rate |
|---|---|---|---|
| history length (results before) | 50-300 | 6000 | 43.8% |
| history length (results before) | 300-1000 | 16696 | 45.1% |
| history length (results before) | 1000-2000 | 18538 | 45.0% |
| history length (results before) | 2000-99999 | 13475 | 44.2% |
| chart repeat rate | 0-0.005 | 11450 | 45.5% |
| chart repeat rate | 0.005-0.01 | 10383 | 45.2% |
| chart repeat rate | 0.01-0.015 | 19374 | 43.8% |
| chart repeat rate | 0.015-1 | 13502 | 45.0% |
| step EP -> result | result = EP repeat | 610 (1.1%) | 78.4% |
| step EP -> result | same tens as EP | 4494 (8.2%) | 51.1% |
| step EP -> result | same units as EP | 4330 (7.9%) | 7.8% |
| step EP -> result | cut tens (tens +5) | 5942 (10.9%) | 53.9% |
| step EP -> result | other | 39883 (72.9%) | 45.7% |

## 4. Organs: drop in top-40 rate when one feature group is shuffled (fold model trained on Sets 7-24, tested on Sets 1-6)

baseline on 4438 rounds: 45.85%

| organ (feature group) | rate when shuffled | loss |
|---|---|---|
| NEW family count | 44.03% | +1.83 |
| gap | 44.50% | +1.35 |
| NEW lag-2 | 45.00% | +0.86 |
| repeat rate | 45.25% | +0.61 |
| NEW tens/units gap + count | 45.27% | +0.59 |
| NEW same column | 45.38% | +0.47 |
| OPEN / CLOSE place | 45.40% | +0.45 |
| EP / ROOT ops (tens/units step) | 45.43% | +0.43 |
| vote / re-rank / NEW F4 / grid places | 45.61% | +0.25 |
| counts 10-300 | 45.81% | +0.05 |
| is EP / ROOT / reverse / cut / double | 45.85% | +0.00 |
| NEW op frequency (own history) | 45.97% | -0.11 |
| EP / ROOT followers | 46.21% | -0.36 |

## 5. Calibration: SUPREME-40 rate by how strong the top-40 score is that round

| round strength (share of total score in top 40) | rounds | rate |
|---|---|---|
| 0.421-0.431 | 10942 | 43.2% |
| 0.431-0.434 | 10942 | 44.6% |
| 0.434-0.439 | 10941 | 44.9% |
| 0.439-0.447 | 10942 | 45.3% |
| 0.447-0.506 | 10942 | 45.6% |

## 6. Missed results: rank bands of the miss vs chance (from 1); done in section 1 (ranks 41-100).
