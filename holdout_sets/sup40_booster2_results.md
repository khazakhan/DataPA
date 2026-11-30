### LEARN (Sets 1-12, 2-fold)

| variant | learn | vs base |
|---|---|---|
| base (SUPREME-40 now) | 43.35% | +0.00 |
| + identity | 43.68% | +0.32 |
| + digit Markov | 42.85% | -0.50 |
| + op context | 43.11% | -0.24 |
| + weekday column | 42.95% | -0.41 |
| + all four | 43.59% | +0.23 |

LEARN best: **+ identity**

### PROVE

| variant | train 1-12 -> 13-24 | z | 4 folds all 24 | z |
|---|---|---|---|---|
| base | 44.18% | | 44.41% | |
| + identity | 44.68% | +1.63 | 44.95% | +2.77 |
| + all four | 44.49% | +1.00 | 44.92% | +2.58 |

Rule: implement only if the LEARN best also wins PROVE (z >= +2 on 13-24 or on 4 folds with 13-24 up).
