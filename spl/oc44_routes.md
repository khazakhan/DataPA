# OC 4x4 routes - find the final formula

56722 rounds on the 24 DAY-24 charts; built 2026-12-19 21:22
Learn = first 65% of each chart, tune = 65-90%, FINAL = newest 10% (judged once).  Chance 16%; FIXED-digit bar shown in R0.

| route | learn | tune | **FINAL (newest 10%)** | FINAL OPEN 4 | FINAL CLOSE 4 | note |
|---|---|---|---|---|---|---|
| R0 FIXED top-4 digits (0,1 most common) - the honest bar | 17.46% | 16.70% | 16.91% | 40.6% | 41.9% | no history used |
| R0 CONTROL shuffled answers seed 1 | 17.28% | 16.63% | 17.13% | 40.7% | 41.3% | must be ~ the bar |
| R0 CONTROL shuffled answers seed 2 | 17.28% | 16.74% | 16.39% | 40.2% | 41.0% | must be ~ the bar |
| R0 CONTROL shuffled answers seed 3 | 17.28% | 17.31% | 17.41% | 41.6% | 42.0% | must be ~ the bar |
| R1 best single rule (+step_cond) | 16.91% | 17.36% | 17.67% | 42.5% | 40.8% | picked on tune |
| R2 logistic formula, all 36 features | 19.10% | 18.41% | 19.25% | 44.0% | 44.0% | linear = a written formula |
| R2b logistic formula, top 8 features only | 18.57% | 17.75% | 18.27% | 42.3% | 42.8% | gap, step_all, lag1, fr5, gap2, rk_gap, lag2, frall |
| R3 boosting {'it': 150, 'lr': 0.05, 'leaves': 7, 'msl': 800} | 20.55% | 18.99% | 18.89% | 43.5% | 42.8% | 96s |
| R3 boosting {'it': 200, 'lr': 0.05, 'leaves': 15, 'msl': 400} | 22.23% | 18.68% | 19.22% | 43.6% | 43.2% | 66s |
| R3 boosting {'it': 300, 'lr': 0.03, 'leaves': 31, 'msl': 400} | 24.67% | 18.92% | 18.60% | 43.1% | 42.6% | 95s |
| R3 boosting {'it': 400, 'lr': 0.05, 'leaves': 15, 'msl': 200} | 22.03% | 18.93% | 19.36% | 43.8% | 43.2% | 37s |
| R4 R3 + per-set long-run digit prior | 19.00% | 18.93% | 18.79% | 42.7% | 43.2% | weight 0.5 |
| R5 ensemble R2 + R3 (rank average) | 20.21% | 18.97% | 19.22% | 44.0% | 43.7% |  |
| R5b ensemble 0.5*R2 + R3 (z scores) | 20.19% | 18.81% | 19.05% | 43.5% | 43.3% |  |

**Winner on tune: R3.  FINAL newest 10%: 18.89% of 5807 rounds (chance 16%, fixed-digit bar 16.91%, shuffled control 16.98%).**
z vs 16%: 6.01;  z vs fixed bar: 4.03
per set on FINAL: 01 23%, 02 18%, 03 19%, 04 23%, 05 19%, 06 18%, 07 19%, 08 18%, 09 17%, 10 21%, 11 20%, 12 18%, 13 26%, 14 19%, 15 17%, 16 22%, 17 20%, 18 16%, 19 18%, 20 16%, 21 18%, 22 16%, 23 18%, 24 23%
sets above 16% on FINAL: 23 of 24

## Unseen sets check (winner type retrained)
| split | judge grid | fixed bar | shuffled control |
|---|---|---|---|
| learn 1-12 -> judge 13-24 | 18.58% | 16.66% | 16.91% |
| learn 13-24 -> judge 1-12 | 18.44% | 17.50% | 17.18% |

## Logistic formula weights (standardised features, + = favours the digit)
gap -0.098 step_all +0.080 lag1 -0.044 fr5 -0.039 gap2 -0.036 rk_gap +0.033 lag2 -0.033 frall +0.027 ofr20 -0.027 col20 -0.026 rk_step +0.023 cutfr20 -0.021 lag6 -0.021 fr20 -0.019 cut_s +0.016 fr50 -0.015 mk1 -0.014 fr10 -0.013 step_cond +0.012 wk2 +0.010 step_50 -0.009 nb_s -0.009 lag3 -0.009 xmk +0.008 fr150 -0.008 rk_fr50 +0.008 mk2 +0.007 lag7 -0.005 rk_mk1 +0.004 oth1 -0.004 wk1 +0.004 oth2 +0.003 cut_o -0.003 jmk +0.002 lag4 -0.002 lag5 +0.001
