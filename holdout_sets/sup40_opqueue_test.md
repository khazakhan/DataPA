### LEARN (Sets 1-12, 2-fold)

| variant | learn | vs base |
|---|---|---|
| base (SUPREME-40 now) | 43.35% | +0.00 |
| + op queue 2 | 43.21% | -0.14 |
| + op queue 3 | 43.35% | +0.00 |
| + op queue 2 and 3 | 43.21% | -0.14 |

LEARN best: **+ op queue 3**

### PROVE

| variant | train 1-12 -> 13-24 | z | 4 folds all 24 | z | sets/day (4 folds) |
|---|---|---|---|---|---|
| base | 44.18% | | 44.41% | | 10.66 |
| + op queue 3 | 44.18% | +0.00 | 44.41% | +0.00 | 10.66 |

Rule (fixed before scoring): go live only if the LEARN best also wins PROVE: z >= +2 on 13-24, or on the 4 folds with 13-24 up.
