### LEARN (Sets 1-12, 2-fold): top-40 rate

| variant | train 1-6 -> 7-12 | train 7-12 -> 1-6 | learn total | vs B |
|---|---|---|---|---|
| B current | 42.81% | 42.27% | 42.57% | +0.00 |
| E all new ops | 43.12% | 43.63% | 43.35% | +0.79 |
| H bigger trees | 42.29% | 42.40% | 42.34% | -0.22 |
| EH new ops + bigger | 43.02% | 43.30% | 43.15% | +0.58 |
| G op freq EP | 43.29% | 42.51% | 42.94% | +0.38 |
| G lag-2 ops | 43.05% | 43.06% | 43.05% | +0.48 |
| G column (7 back) | 43.21% | 42.40% | 42.85% | +0.28 |
| G tens/units gap+count | 42.82% | 43.37% | 43.07% | +0.50 |
| G family | 42.45% | 43.81% | 43.06% | +0.49 |

Best on LEARN: **E all new ops**

### PROVE (train Sets 1-12 -> test Sets 13-24, never seen)

| variant | rate | sets/day of 12 | only this | only B | z |
|---|---|---|---|---|---|
| B current | 43.78% | 5.33 | | | |
| E all new ops (learn best) | 44.18% | 5.35 | 3667 | 3567 | +1.18 |
| EH new ops + bigger | 44.08% | 5.28 | 3855 | 3780 | +0.86 |
| H bigger trees | 43.58% | 5.34 | 1633 | 1683 | -0.87 |

Rule: implement only if the LEARN-best variant also beats B on PROVE with z >= +2.
