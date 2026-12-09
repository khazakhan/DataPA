# NEAR-1 deep dive (fair SUPREME-40 out-of-fold scores, Sets 1-24)

Rounds: 54709. SUPREME-40 pass rate: 44.41% (10.66 sets/day).

## A. Are misses really "1 away" more than chance?

| Neighbour kind | misses 1 away (observed) | expected from list shape | ratio |
|---|---|---|---|
| num1 | 53.5% | 51.4% | 1.040 |
| num10 | 57.5% | 57.1% | 1.006 |
| open1 | 62.6% | 61.9% | 1.011 |
| close1 | 52.3% | 50.1% | 1.044 |
| digit1 | 82.7% | 81.4% | 1.016 |
| rev | 33.3% | 32.6% | 1.024 |
| cut | 52.8% | 51.8% | 1.019 |

## B. Neighbour-aware 40 (tuned on one half of the sets, judged on the other)

| kind | best a (1-12) | sets 13-24: base -> new | best a (13-24) | sets 1-12: base -> new | both halves change (pts) |
|---|---|---|---|---|---|
| num1 | -0.05 | 44.31 -> 44.32 | -0.2 | 44.49 -> 44.35 | -0.07 |
| num10 | -0.1 | 44.31 -> 44.40 | -0.05 | 44.49 -> 44.60 | +0.10 |
| open1 | -0.05 | 44.31 -> 44.41 | +0.1 | 44.49 -> 44.22 | -0.08 |
| close1 | +0.05 | 44.31 -> 44.46 | +0.05 | 44.49 -> 44.57 | +0.11 |
| digit1 | +0.05 | 44.31 -> 44.45 | +0.05 | 44.49 -> 44.53 | +0.09 |
| rev | -0.05 | 44.31 -> 44.21 | +0.05 | 44.49 -> 44.40 | -0.10 |
| cut | -0.2 | 44.31 -> 44.31 | -0.2 | 44.49 -> 44.55 | +0.03 |

## C. Boost numbers 1 away from the previous result

| kind | boost b (tuned 1-12) | 13-24 base -> new | boost (tuned 13-24) | 1-12 base -> new |
|---|---|---|---|---|
| num1 | +0.1 | 44.31 -> 44.29 | -0.3 | 44.49 -> 44.46 |
| digit1 | -0.05 | 44.31 -> 44.40 | -0.3 | 44.49 -> 44.45 |

## D. What it would take

Misses with the result 1 away (num+-1) from a list number: 16269 of 30415 misses (53.5%).
To also hold every +-1 neighbour of the 40 you need on average 71 numbers (cap is 40).

## E. Second-stage model (own + neighbour scores)

E. Second-stage model with neighbour features: 44.31 -> 44.25 | 44.49 -> 44.63
