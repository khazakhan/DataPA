# OC 4x4 round 2 - deeper improvements

56743 rounds; 2026-12-20 01:21; learn <65%, tune 65-90%, FINAL newest 10%

| route | learn | tune | **FINAL** | FINAL OPEN 4 | FINAL CLOSE 4 | note |
|---|---|---|---|---|---|---|
| V1 current formula (36 features, logistic+boosting) | 19.56% | 18.65% | 18.97% | 43.0% | 44.0% | reference 58s |
| V2 + 18 new features (54) | 20.02% | 18.61% | 19.28% | 43.6% | 43.7% | 91s |
| V2a boosting only (54) | 20.46% | 18.66% | 19.29% | 43.6% | 43.4% |  |
| V2b logistic only (54) | 19.12% | 18.68% | 18.71% | 43.9% | 43.2% |  |
| V3 V2 + set identity | 20.29% | 18.42% | 19.43% | 44.4% | 43.3% | 80s |
| V4 V2 + recent rounds weighted higher | 19.84% | 18.73% | 19.60% | 44.0% | 43.8% | 111s |
| V5 V2 with separate OPEN / CLOSE models | 20.54% | 18.45% | 18.64% | 43.7% | 42.9% | 265s |
| V6 V2 bagged (5 boosting models, 70% features each) | 19.84% | 18.60% | 19.21% | 43.6% | 43.7% | 436s |

**Winner on TUNE: V4** (tune 18.73% vs V1 18.65%); FINAL 19.60% vs V1 18.97%
TUNE: V4 alone hit 857, V1 alone hit 845; sign test z 0.29
FINAL: V4 alone hit 371, V1 alone hit 334; sign test z 1.39

## 16-number shapes with the winner scores (FINAL)
| shape | FINAL | tune |
|---|---|---|
| OPEN 4 x CLOSE 4 | 19.60% | 18.73% |
| OPEN 5 x CLOSE 3 | 17.99% | 17.42% |
| OPEN 3 x CLOSE 5 | 18.19% | 17.57% |
| best 16 numbers (no grid) | 19.59% | 19.07% |

## Unseen sets (winner vs V1, retrained)
| split | V1 | winner |
|---|---|---|
| learn 1-12 -> judge 13-24 | 18.58% | 18.39% |
| learn 13-24 -> judge 1-12 | 18.77% | 18.61% |
