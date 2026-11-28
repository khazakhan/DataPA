# Guaranteed-number search 2026-11-29 (102 new signals x 100 numbers x 54,709 rounds; search 1-8 / filter 9-16 / final 17-24)

## Pass 1: rules firing 40+ times
rows: A 1695000 B 2101900 C 1674000; rounds A 16950 B 21019 C 16740; base precision 1%

### Top 25 after SEARCH (1-8) and FILTER (9-16); FINAL TEST (17-24) shown once
| Rule (all true) | Search 1-8 | Filter 9-16 | FINAL 17-24 | Fires per 100 rounds (17-24) |
|---|---|---|---|---|
| rev EP + units step 8 EP + tens step 7 ROOT + OPEN 4 + CLOSE 4 | 6/70 = 8.6% | 3/59 = 5.1% | **1/40 = 2.5%** | 0.2 |
| rev EP + tens step 2 EP + tens step 7 ROOT + OPEN 4 + CLOSE 4 | 6/70 = 8.6% | 3/59 = 5.1% | **1/40 = 2.5%** | 0.2 |
| tens step 7 EP + family col-3 + vote top 1 + CLOSE 4 | 5/59 = 8.5% | 3/63 = 4.8% | **1/54 = 1.9%** | 0.3 |
| tens step 7 EP + family col-3 + vote top 1 + FINAL 4 + CLOSE 4 | 5/59 = 8.5% | 3/63 = 4.8% | **1/54 = 1.9%** | 0.3 |
| tens step 7 EP + family col-3 + vote top 1 + vote top 40 + CLOSE 4 | 5/59 = 8.5% | 3/63 = 4.8% | **1/54 = 1.9%** | 0.3 |
| tens step 7 EP + family col-3 + vote top 1 + vote top 12 + CLOSE 4 | 5/59 = 8.5% | 3/63 = 4.8% | **1/54 = 1.9%** | 0.3 |
| tens step 7 EP + family col-3 + vote top 1 + vote top 4 + CLOSE 4 | 5/59 = 8.5% | 3/63 = 4.8% | **1/54 = 1.9%** | 0.3 |
| followed ROOT->EP before + seen last 30 + vote top 12 + FINAL 4 + OPEN 4 | 5/46 = 10.9% | 2/45 = 4.4% | **0/25 = 0.0%** | 0.1 |
| rev EP + units step 8 EP + tens step 7 ROOT + gap >= 100 + OPEN 4 | 5/40 = 12.5% | 2/46 = 4.3% | **1/33 = 3.0%** | 0.2 |
| rev EP + tens step 2 EP + tens step 7 ROOT + gap >= 100 + OPEN 4 | 5/40 = 12.5% | 2/46 = 4.3% | **1/33 = 3.0%** | 0.2 |
| followed ROOT->EP before + seen last 30 + vote top 40 + FINAL 4 + OPEN 4 | 5/51 = 9.8% | 2/47 = 4.3% | **0/32 = 0.0%** | 0.2 |
| followed ROOT->EP before + seen last 30 + vote top 4 + FINAL 4 + CLOSE 4 | 4/44 = 9.1% | 2/47 = 4.3% | **0/22 = 0.0%** | 0.1 |
| followed ROOT->EP before + seen last 30 + vote top 12 + OPEN 4 | 6/74 = 8.1% | 3/88 = 3.4% | **0/44 = 0.0%** | 0.3 |
| followed ROOT->EP before + seen last 30 + vote top 12 + vote top 40 + OPEN 4 | 6/74 = 8.1% | 3/88 = 3.4% | **0/44 = 0.0%** | 0.3 |
| followed EP before + followed ROOT->EP before + seen last 30 + vote top 12 + OPEN 4 | 6/74 = 8.1% | 3/88 = 3.4% | **0/44 = 0.0%** | 0.3 |
| followed ROOT->EP before + seen last 30 + vote top 12 + FINAL 4 | 6/69 = 8.7% | 3/91 = 3.3% | **0/54 = 0.0%** | 0.3 |
| followed ROOT->EP before + seen last 30 + vote top 12 + vote top 40 + FINAL 4 | 6/69 = 8.7% | 3/91 = 3.3% | **0/54 = 0.0%** | 0.3 |
| followed EP before + followed ROOT->EP before + seen last 30 + vote top 12 + FINAL 4 | 6/69 = 8.7% | 3/91 = 3.3% | **0/54 = 0.0%** | 0.3 |
| followed ROOT->EP before + seen last 30 + vote top 12 + FINAL 4 + CLOSE 4 | 4/44 = 9.1% | 2/49 = 4.1% | **0/24 = 0.0%** | 0.1 |
| followed ROOT->EP before + seen last 30 + vote top 40 + FINAL 4 | 6/75 = 8.0% | 3/96 = 3.1% | **0/64 = 0.0%** | 0.4 |
| followed EP before + followed ROOT->EP before + seen last 30 + vote top 40 + FINAL 4 | 6/75 = 8.0% | 3/96 = 3.1% | **0/64 = 0.0%** | 0.4 |
| family col-3 + in column last 4 rows + vote top 1 + OPEN 4 + CLOSE 4 | 5/51 = 9.8% | 2/53 = 3.8% | **0/45 = 0.0%** | 0.3 |
| tens step 7 EP + family col-3 + vote top 1 + FINAL 4 | 9/130 = 6.9% | 4/151 = 2.6% | **1/126 = 0.8%** | 0.8 |
| tens step 7 EP + family col-3 + vote top 1 + vote top 40 + FINAL 4 | 9/130 = 6.9% | 4/151 = 2.6% | **1/126 = 0.8%** | 0.8 |
| tens step 7 EP + family col-3 + vote top 1 + vote top 40 | 9/130 = 6.9% | 4/151 = 2.6% | **1/126 = 0.8%** | 0.8 |

### Highest raw precision in SEARCH (min 40 fires) and what happened later
| Rule | Search 1-8 | Filter 9-16 | FINAL 17-24 |
|---|---|---|---|
| family col-3 + followed EP before + seen last 30 + vote top 1 + CLOSE 4 | 7/45 = 15.6% | 0/61 = 0.0% | 0/24 = 0.0% |
| = col-3 + followed EP before + vote top 4 + FINAL 4 + OPEN 4 | 6/45 = 13.3% | 1/44 = 2.3% | 0/41 = 0.0% |
| tens=units of ROOT + family col-3 + seen last 30 + vote top 1 | 6/46 = 13.0% | 1/59 = 1.7% | 0/39 = 0.0% |
| tens=units of ROOT + family col-3 + seen last 30 + vote top 1 + vote top 4 | 6/46 = 13.0% | 1/59 = 1.7% | 0/39 = 0.0% |
| tens=units of ROOT + family col-3 + seen last 30 + vote top 1 + vote top 12 | 6/46 = 13.0% | 1/59 = 1.7% | 0/39 = 0.0% |
| tens=units of ROOT + family col-3 + seen last 30 + vote top 1 + vote top 40 | 6/46 = 13.0% | 1/59 = 1.7% | 0/39 = 0.0% |
| tens=units of ROOT + family col-3 + seen last 30 + vote top 1 + FINAL 4 | 6/46 = 13.0% | 1/59 = 1.7% | 0/39 = 0.0% |
| family col-3 + followed EP before + seen last 30 + vote top 1 | 9/71 = 12.7% | 2/119 = 1.7% | 1/49 = 2.0% |
| family col-3 + followed EP before + seen last 30 + vote top 1 + vote top 4 | 9/71 = 12.7% | 2/119 = 1.7% | 1/49 = 2.0% |
| family col-3 + followed EP before + seen last 30 + vote top 1 + vote top 12 | 9/71 = 12.7% | 2/119 = 1.7% | 1/49 = 2.0% |

## Pass 2: rules firing 500+ times
rows: A 1695000 B 2101900 C 1674000; rounds A 16950 B 21019 C 16740; base precision 1%

### Top 25 after SEARCH (1-8) and FILTER (9-16); FINAL TEST (17-24) shown once
| Rule (all true) | Search 1-8 | Filter 9-16 | FINAL 17-24 | Fires per 100 rounds (17-24) |
|---|---|---|---|---|
| family col-3 + vote top 1 + FINAL 4 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 40 + FINAL 4 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 40 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 12 + FINAL 4 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 12 + vote top 40 + FINAL 4 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 12 + vote top 40 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 12 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 4 + FINAL 4 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 4 + vote top 40 + FINAL 4 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 4 + vote top 40 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 4 + vote top 12 + FINAL 4 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 4 + vote top 12 + vote top 40 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 4 + vote top 12 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 + vote top 4 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| family col-3 + vote top 1 | 36/1381 = 2.6% | 27/1686 = 1.6% | **11/1328 = 0.8%** | 7.9 |
| tens step 0 EP + tens step 5 ROOT + seen last 30 + FINAL 4 + OPEN 4 | 32/1165 = 2.7% | 15/833 = 1.8% | **11/885 = 1.2%** | 5.3 |
| same tens EP + tens step 5 ROOT + seen last 30 + FINAL 4 + OPEN 4 | 32/1165 = 2.7% | 15/833 = 1.8% | **11/885 = 1.2%** | 5.3 |
| family col-3 + vote top 1 + OPEN 4 | 21/698 = 3.0% | 14/821 = 1.7% | **5/672 = 0.7%** | 4.0 |
| family col-3 + vote top 1 + FINAL 4 + OPEN 4 | 21/698 = 3.0% | 14/821 = 1.7% | **5/672 = 0.7%** | 4.0 |
| family col-3 + vote top 1 + vote top 40 + OPEN 4 | 21/698 = 3.0% | 14/821 = 1.7% | **5/672 = 0.7%** | 4.0 |
| family col-3 + vote top 1 + vote top 40 + FINAL 4 + OPEN 4 | 21/698 = 3.0% | 14/821 = 1.7% | **5/672 = 0.7%** | 4.0 |
| family col-3 + vote top 1 + vote top 12 + OPEN 4 | 21/698 = 3.0% | 14/821 = 1.7% | **5/672 = 0.7%** | 4.0 |
| family col-3 + vote top 1 + vote top 12 + FINAL 4 + OPEN 4 | 21/698 = 3.0% | 14/821 = 1.7% | **5/672 = 0.7%** | 4.0 |
| family col-3 + vote top 1 + vote top 12 + vote top 40 + OPEN 4 | 21/698 = 3.0% | 14/821 = 1.7% | **5/672 = 0.7%** | 4.0 |
| family col-3 + vote top 1 + vote top 4 + OPEN 4 | 21/698 = 3.0% | 14/821 = 1.7% | **5/672 = 0.7%** | 4.0 |

### Highest raw precision in SEARCH (min 40 fires) and what happened later
| Rule | Search 1-8 | Filter 9-16 | FINAL 17-24 |
|---|---|---|---|
| units step 1 ROOT + tens step 5 ROOT + vote bottom 30 + OPEN 2 | 17/504 = 3.4% | 6/474 = 1.3% | 7/497 = 1.4% |
| units step 1 ROOT + tens step 5 ROOT + vote bottom 30 + OPEN 2 + OPEN 4 | 17/504 = 3.4% | 6/474 = 1.3% | 7/497 = 1.4% |
| = col-3 + vote top 4 + FINAL 4 | 17/509 = 3.3% | 4/587 = 0.7% | 5/509 = 1.0% |
| = col-3 + family col-3 + vote top 4 + FINAL 4 | 17/509 = 3.3% | 4/587 = 0.7% | 5/509 = 1.0% |
| = col-3 + in column last 4 rows + vote top 4 + FINAL 4 | 17/509 = 3.3% | 4/587 = 0.7% | 5/509 = 1.0% |
| = col-3 + seen last 30 + vote top 4 + FINAL 4 | 17/509 = 3.3% | 4/587 = 0.7% | 5/509 = 1.0% |
| = col-3 + vote top 4 + vote top 12 + FINAL 4 | 17/509 = 3.3% | 4/587 = 0.7% | 5/509 = 1.0% |
| = col-3 + vote top 4 + vote top 40 + FINAL 4 | 17/509 = 3.3% | 4/587 = 0.7% | 5/509 = 1.0% |
| = col-3 + family col-3 + in column last 4 rows + vote top 4 + FINAL 4 | 17/509 = 3.3% | 4/587 = 0.7% | 5/509 = 1.0% |
| = col-3 + family col-3 + seen last 30 + vote top 4 + FINAL 4 | 17/509 = 3.3% | 4/587 = 0.7% | 5/509 = 1.0% |

Verdict: no rule survived the final test; nothing implemented. ★ STAR (2.36% on Sets 13-24) stays the strongest single-number pointer.
