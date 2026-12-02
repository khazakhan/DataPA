# 24-chart specialist test: rule (2026-12-02, written BEFORE the TEST 20% was scored)

specialist24_rule.md).  For each of Sets 1-24 separately: LEARN = the chart's first 80% of rounds, TEST = its last 20%.
Base = the live SUPREME-40 team score of every round from models that never saw that chart (4 folds, fullscan cache).
S1 (one tweak per chart): score = base_z + w * feature_z (both standardised inside the round), one of the 40 SUPREME
   features and w in {-1, -.5, -.25, .25, .5, 1}, or no tweak; picked on LEARN only, kept only if it adds 1%+ held on LEARN.
S2 (own model per chart): a small model (HGB 100 trees, 15 leaves, min leaf 200) fit on the chart's LEARN rounds only,
   blended 1 : 2 with the base (z scores).
PASS (each, two ideas so z >= 2.24): TEST rounds of all 24 charts together, top 40 held, paired z v live >= +2.24 AND
   not worse on more than 8 of 24 charts.  Report only; if one passes, ask the user before the page changes.
Usage: python3 tools/specialist24_test.py <cache dir> <out.md> [--check]
   --check: code check inside LEARN only (first 60% -> 60-80%); the TEST 20% is not touched."""
import sys, os, math, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB

## Code check (inside LEARN only: learn 0-60%, scored 60-80%; the TEST 20% not used)

| Set | test rounds | live | S1 | S1 tweak | S2 |
|---|---|---|---|---|---|
| 01 | 252 | 43.25% | 41.67% | f37 x 0.5 | 51.19% |
| 02 | 603 | 49.42% | 49.25% | f3 x -0.25 | 48.26% |
| 03 | 252 | 44.44% | 44.44% | f32 x 1 | 45.24% |
| 04 | 383 | 46.48% | 47.00% | f23 x -0.25 | 42.82% |
| 05 | 570 | 42.81% | 43.33% | f35 x 0.5 | 44.21% |
| 06 | 602 | 43.19% | 46.51% | f1 x 1 | 45.51% |
| 07 | 251 | 45.02% | 47.41% | f4 x -0.5 | 43.82% |
| 08 | 476 | 42.86% | 42.65% | f10 x -0.25 | 43.91% |
| 09 | 799 | 43.68% | 41.18% | f35 x 1 | 44.81% |
| 10 | 256 | 46.09% | 45.70% | f15 x 0.5 | 45.31% |
| 11 | 654 | 42.81% | 42.35% | f34 x 0.5 | 41.90% |
| 12 | 811 | 42.66% | 43.03% | f10 x -0.5 | 44.76% |
| 13 | 384 | 47.66% | 49.22% | f3 x -0.5 | 44.79% |
| 14 | 539 | 48.05% | 47.31% | f1 x -0.5 | 49.35% |
| 15 | 511 | 43.05% | 41.88% | f36 x -1 | 43.44% |
| 16 | 250 | 49.20% | 48.00% | f10 x 0.25 | 47.60% |
| 17 | 651 | 44.09% | 49.46% | f34 x 1 | 45.01% |
| 18 | 473 | 47.99% | 45.24% | f25 x 1 | 47.36% |
| 19 | 447 | 40.94% | 42.73% | f23 x -0.5 | 40.94% |
| 20 | 505 | 41.58% | 41.98% | f26 x -0.5 | 42.97% |
| 21 | 370 | 47.30% | 45.41% | f9 x -1 | 48.11% |
| 22 | 169 | 42.60% | 46.15% | f15 x -0.5 | 43.20% |
| 23 | 514 | 47.47% | 45.91% | f24 x -0.5 | 47.67% |
| 24 | 218 | 45.41% | 46.33% | f39 x 1 | 49.54% |
| **all** | 10940 | 44.73% | 44.93% | | 45.28% |

S1: only S1 1051 / only live 1029, z +0.48, worse on 12 of 24 charts -> FAIL
S2: only S2 660 / only live 599, z +1.72, worse on 8 of 24 charts -> FAIL

(code check: learn 0-60%, scored 60-80%; the TEST 20% was not used)

Runs by itself after the follower test (tools/specialist24_run.sh); result committed to holdout_sets/specialist24_results.md.
