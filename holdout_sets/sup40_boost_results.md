check: 1-24 44.72, 25-26 40.96, 27-29 43.60

# B. Round grade

| Grade | Sets | graded n | held | rest n | held | z |
|---|---|---|---|---|---|---|
| B1 past 200 >= 0.465 | 1-12 | 9168 | 45.18% | 17981 | 44.64% | +0.84 |
| B1 past 200 >= 0.465 | 13-24 | 7374 | 46.18% | 15386 | 44.18% | +2.84 |
| B1 past 200 >= 0.465 | 25-29 | 1398 | 43.99% | 4475 | 42.61% | +0.91 |
| **B1 past 200 >= 0.465** | | | | | | **FAIL** |
| B2 repeat < 0.6% | 1-12 | 8276 | 45.17% | 18873 | 44.67% | +0.75 |
| B2 repeat < 0.6% | 13-24 | 4399 | 47.12% | 18361 | 44.27% | +3.42 |
| B2 repeat < 0.6% | 25-29 | 1109 | 42.02% | 4764 | 43.16% | -0.69 |
| **B2 repeat < 0.6%** | | | | | | **FAIL** |
| B3 both | 1-12 | 3073 | 45.36% | 24076 | 44.75% | +0.64 |
| B3 both | 13-24 | 2148 | 48.46% | 20612 | 44.44% | +3.56 |
| B3 both | 25-29 | 305 | 42.62% | 5568 | 42.96% | -0.12 |
| **B3 both** | | | | | | **FAIL** |

# A. Same-day link

7,766,298 pair-offset-relation tests; found p < 1e-9: 4; control 13/24 found: True
- Set 13 -> Set 24, equal, offset +0 days: first 60% 572 of 1125, last 40% 8 of 522, p 0.16 (control)
- Set 24 -> Set 13, equal, offset +0 days: first 60% 572 of 985, last 40% 8 of 662, p 0.34 (control)
- Set 24 -> Set 13, reverse, offset +0 days: first 60% 55 of 985, last 40% 7 of 662, p 0.49 (control)
- Set 13 -> Set 24, reverse, offset +0 days: first 60% 55 of 1125, last 40% 7 of 522, p 0.27 (control)

VERDICT A: FAIL - no chart predicts another
