# DELTA FORMULAS (EP / ROOT operations with Delta changes) – fair test v SUPREME-40

52904 rounds, Sets 01-24. 134 formulas (all OPEN/CLOSE combinations of EP x, EP y, ROOT x, ROOT y, as is or Δ, on EP or ROOT, + 6 merged).
User's Delta: -1 → nc or cut, +1 → nc or cut, -2 → +2, +2 → -2, cut → cut or nc. Chosen on the EARLY half for the rest: nc → nc, c1 → cut+nc, c2 → as is.

Every choice (Delta, best formulas, weights) is made on the EARLY half of each set and judged on the LATE half + LAST YEAR. "× chance" = hit rate ÷ (list size %).

## Your example formulas

| Formula | avg size | late hit | late × chance | last year × chance |
|---|---|---|---|---|
| EP Res: OPEN EP(Δx) · CLOSE EP(Δy) | 2.28 | 2.25% | 0.99 | 0.97 |
| EP Res: OPEN EP(y) · CLOSE Root(Δy) | 1.51 | 1.52% | 1.00 | 1.18 |
| EP Res: OPEN Root(Δx) · CLOSE EP(x) | 1.51 | 1.56% | 1.03 | 1.01 |
| EP Res: OPEN Root(Δx) · CLOSE EP(Δy) | 2.29 | 2.26% | 0.99 | 0.90 |
| EP Res: OPEN Root(Δy) · CLOSE EP(Δx) | 2.29 | 2.29% | 1.00 | 0.98 |
| EP Res: OPEN EP(Δy) · CLOSE EP(x) | 1.51 | 1.69% | 1.12 | 1.04 |
| EP Res: merged EP+ROOT (cancel+split) | 8.72 | 8.41% | 0.96 | 1.00 |

## Top 10 of all formulas (picked on EARLY, judged on LATE / LAST YEAR)

| # | Formula | avg size | early × chance | **late × chance** | **last year × chance** |
|---|---|---|---|---|---|
| 1 | ROOT Res: OPEN Root(y) · CLOSE Root(x) | 1.00 | 1.17 | 1.01 | 0.94 |
| 2 | ROOT Res: OPEN EP(y) · CLOSE Root(Δy) | 1.51 | 1.14 | 0.99 | 0.88 |
| 3 | ROOT Res: OPEN EP(y) · CLOSE EP(x) | 1.00 | 1.14 | 1.04 | 1.11 |
| 4 | EP Res: OPEN EP(Δy) · CLOSE EP(x) | 1.51 | 1.12 | 1.12 | 1.04 |
| 5 | ROOT Res: OPEN Root(x) · CLOSE Root(x) | 1.00 | 1.12 | 1.04 | 1.08 |
| 6 | EP Res: OPEN Root(Δy) · CLOSE Root(Δx) | 2.29 | 1.12 | 0.97 | 0.92 |
| 7 | ROOT Res: merged EP+ROOT (sum) | 1.00 | 1.11 | 1.04 | 0.96 |
| 8 | ROOT Res: OPEN EP(y) · CLOSE Root(Δx) | 1.51 | 1.10 | 0.97 | 0.94 |
| 9 | ROOT Res: OPEN Root(y) · CLOSE Root(Δx) | 1.51 | 1.10 | 0.96 | 0.90 |
| 10 | ROOT Res: OPEN EP(y) · CLOSE EP(Δx) | 1.51 | 1.10 | 1.02 | 1.02 |

All 134 formulas on the LATE half: mean 0.975 × chance, best 1.13, worst 0.83 (1.00 = pure chance).

## Lists from the best formulas v SUPREME-40 at the SAME size

| Formulas used (top N on early) | avg size | late: formulas | late: SUPREME same size | last year: formulas | last year: SUPREME same size |
|---|---|---|---|---|---|
| top 1 | 1.0 | 1.01% | 1.28% | 0.94% | 1.36% |
| top 3 | 3.3 | 3.32% | 4.07% | 3.22% | 4.41% |
| top 5 | 5.6 | 5.82% | 7.00% | 5.63% | 7.35% |
| top 10 | 10.5 | 10.64% | 12.82% | 10.27% | 12.85% |
| top 20 | 18.2 | 18.26% | 21.51% | 17.91% | 21.94% |
| top 134 | 37.0 | 36.89% | 41.35% | 37.34% | 41.98% |

## SUPREME-40 + formula votes (top 20 formulas push their numbers up; size stays 40)

| vote weight | early | **late** | **last year** |
|---|---|---|---|
| SUPREME-40 as now | 44.16% | 44.60% | 45.33% |
| 0.002 | 43.95% | 43.63% | 43.93% |
| 0.005 | 43.61% | 43.20% | 43.30% |
| 0.01 | 43.50% | 43.04% | 43.03% |
| 0.02 | 43.50% | 43.04% | 43.03% |
| 0.05 | 43.50% | 43.04% | 43.03% |

Best weight on EARLY = 0: LATE +0 rounds, LAST YEAR +0 rounds v SUPREME-40 as now.

## Delta choice (early half, hits per number)

- nc → nc: 0.965%
- nc → nc+cut: 0.932%
- c1 → flip: 0.994%
- c1 → both c±1: 0.980%
- c1 → cut+nc: 0.999%
- c1 → uncut (±1): 0.964%
- c1 → as is: 0.961%
- c2 → flip: 0.977%
- c2 → both c±2: 0.999%
- c2 → uncut (±2): 0.994%
- c2 → as is: 1.018%
