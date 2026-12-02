# New charts: final step

## 1. Leak check (4 results in a row, same row)

| Chart | group | rows | rows not used |
|---|---|---|---|
| 1 | learn | 473 | 1 (254-254) |
| 4 | learn | 307 | 0 |
| 5 | learn | 125 | 0 |
| 6 | learn | 287 | 0 |
| 8 | learn | 199 | 0 |
| 9 | learn | 212 | 1 (94-94) |
| 10 | learn | 212 | 0 |
| 17 | learn | 302 | 0 |
| 20 | learn | 127 | 53 (1-56) |
| 21 | learn | 146 | 0 |
| 22 | learn | 88 | 0 |
| 23 | learn | 295 | 48 (1-55) |
| 24 | learn | 495 | 53 (239-485) |
| 25 | learn | 141 | 0 |
| 26 | learn | 89 | 1 (17-17) |
| 27 | learn | 205 | 5 (2-6) |
| 28 | learn | 258 | 138 (1-187) |
| 2 | LOCKED | 314 | 0 |
| 3 | LOCKED | 478 | 0 |
| 11 | LOCKED | 153 | 0 |
| 12 | LOCKED | 199 | 40 (1-43) |
| 13 | LOCKED | 156 | 0 |
| 14 | LOCKED | 179 | 0 |
| 15 | LOCKED | 182 | 0 |
| 16 | LOCKED | 32 | 0 |
| 18 | LOCKED | 360 | 1 (73-73) |
| 19 | LOCKED | 149 | 0 |

Sets 1-24: 54709 rounds; B changed the column features of the narrow sets
learn chart 1: 3157 rounds
learn chart 4: 1806 rounds
learn chart 5: 806 rounds
learn chart 6: 1341 rounds
learn chart 8: 1323 rounds
learn chart 9: 1404 rounds
learn chart 10: 1408 rounds
learn chart 17: 2030 rounds
learn chart 20: 500 rounds
learn chart 21: 952 rounds
learn chart 22: 461 rounds
learn chart 23: 1404 rounds
learn chart 24: 3003 rounds
learn chart 25: 914 rounds
learn chart 26: 545 rounds
learn chart 27: 1355 rounds
learn chart 28: 824 rounds
LEARN rounds used: 23233
fold 0 done
fold 1 done
fold 2 done
fold 3 done
fold 0 done
fold 1 done
fold 2 done
fold 3 done

## 2. A or B (4 folds, Sets 1-24 + LEARN, 77942 rounds)

| A (more data) | B (+ true column) | only B / only A | z |
|---|---|---|---|
| 44.62% | 44.50% | 4747 / 4844 | -0.99 |

Chosen for the locked test: **A**
team A model trained

## 3. LOCKED TEST (scored once): live SUPREME-40 v new team A

| Chart | rounds | live | new | only new / only live | z |
|---|---|---|---|---|---|
| 2 | 2114 | 44.56% | 44.13% | 193 / 202 | -0.45 |
| 3 | 2705 | 42.00% | 40.96% | 236 / 264 | -1.25 |
| 11 | 986 | 41.58% | 45.23% | 111 / 75 | +2.64 |
| 12 | 1090 | 44.86% | 46.70% | 122 / 102 | +1.34 |
| 13 | 1022 | 46.97% | 52.64% | 151 / 93 | +3.71 |
| 14 | 1194 | 62.40% | 65.75% | 144 / 104 | +2.54 |
| 15 | 1215 | 41.15% | 44.44% | 136 / 96 | +2.63 |
| 16 | 123 | 40.65% | 43.90% | 15 / 11 | +0.78 |
| 18 | 2045 | 42.84% | 43.18% | 155 / 148 | +0.40 |
| 19 | 983 | 41.20% | 43.44% | 109 / 87 | +1.57 |
| **all 10** | 13477 | 44.77% | 46.17% | 1372 / 1182 | +3.76 |
| **without 13 14 15** | 10046 | 42.88% | 43.40% | 941 / 889 | +1.22 |

Live v chance 40%: z +11.29.  Charts where new is ahead: 8 of 10.

DECISION: NEW TEAM BETTER - ask the user before it goes live
