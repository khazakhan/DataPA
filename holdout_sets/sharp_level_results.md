# SHARP PICK upgrade (2026-11-29)

## 1. 21 single-number methods (tools/sharp2_study.py)

| Repeat band | rounds L/P | best on Sets 1-12 | its learn | its prove | live SHARP learn | live SHARP prove |
|---|---|---|---|---|---|---|
| 0.0-0.5% | 7616/3834 | F4 top EP follower | 1.42% | 1.04% | 1.26% | 1.28% |
| 0.5-1.0% | 4156/6227 | OC best (open1 x close1) | 1.23% | 1.14% | 1.11% | 1.14% |
| 1.0-1.5% | 12244/7130 | LIVE SHARP | 1.29% | 1.36% | 1.29% | 1.36% |
| 1.5-2.0% | 3460/4299 | LIVE SHARP | 1.39% | 1.58% | 1.39% | 1.58% |
| 2.0-3.0% | 2034/2807 | LIVE SHARP | 1.57% | 1.71% | 1.57% | 1.71% |
| 3.0-99.0% | 39/863 | F4 #1 | 5.13% | 1.62% | 0.00% | 2.78% |

| Single method, every round | Sets 1-12 | Sets 13-24 | all 24 |
|---|---|---|---|
| F4 slot4 | 1.30% | 1.47% | 1.38% |
| LIVE SHARP | 1.29% | 1.42% | 1.35% |
| shortest gap | 1.12% | 1.19% | 1.15% |
| F4 family-strong | 1.11% | 1.20% | 1.15% |
| F4 #2 | 1.19% | 1.10% | 1.15% |
| OC best (open1 x close1) | 1.18% | 1.11% | 1.15% |
| F4 hot 100 | 1.14% | 1.14% | 1.14% |
| EP | 1.02% | 1.23% | 1.11% |
| F4 STRONG20 | 1.07% | 1.16% | 1.11% |
| F4 #1 | 1.06% | 1.16% | 1.11% |
| F4 #3 | 1.13% | 1.07% | 1.10% |
| F4 hot 30 | 1.09% | 1.11% | 1.10% |
| F4 shortest gap | 1.07% | 1.14% | 1.10% |
| vote #1 | 1.08% | 1.12% | 1.10% |
| F4 top EP follower | 1.10% | 1.09% | 1.09% |
| F4 longest gap | 1.14% | 1.02% | 1.08% |
| family-strong | 1.05% | 1.09% | 1.06% |
| hot 100 | 0.93% | 1.16% | 1.03% |
| hot 30 | 0.99% | 1.01% | 1.00% |
| top EP follower | 1.02% | 0.94% | 0.99% |
| top ROOT follower | 1.02% | 0.90% | 0.96% |

BAND-CHOSEN rule: learn 1.35%, prove 1.34%; prove paired vs live SHARP: new-only 66, live-only 85, z = -1.55

## 2. Levels - implemented on the page (tools/sharp_level_study.py)

| Level | share of rounds | Sets 1-12 | Sets 13-24 | quarters 1-6 / 7-12 / 13-18 / 19-24 | all 24 | about 1 in |
|---|---|---|---|---|---|---|
| STAR | 4.1% | 20/930 = 2.15% | 31/1301 = 2.38% | 1.97 / 11.76 / 2.57 / 1.83 | 51/2231 = 2.29% | 44 |
| STRONG | 13.7% | 50/3293 = 1.52% | 78/4179 = 1.87% | 1.66 / 0.00 / 1.90 / 1.81 | 128/7472 = 1.71% | 58 |
| SHARP | 42.4% | 168/13554 = 1.24% | 128/9619 = 1.33% | 1.11 / 1.32 / 1.46 / 1.25 | 296/23173 = 1.28% | 78 |
| PLAIN | 39.9% | 142/11772 = 1.21% | 120/10061 = 1.19% | 1.32 / 1.14 / 1.16 / 1.25 | 262/21833 = 1.20% | 83 |
