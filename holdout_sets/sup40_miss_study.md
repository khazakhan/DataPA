SUPREME-40 (fair 4-fold, single model): 44.41% of 54709 rounds = 10.66 sets/day

A. Hit rate per place (chance 1%):
  1-10: 1.21% | 11-20: 1.12% | 21-30: 1.06% | 31-40: 1.05% | 41-50: 1.03% | 51-60: 0.99% | 61-80: 0.96% | 81-100: 0.81%

B. Result types (share of results | SUPREME-40 pass rate when true):
  epr    1.1% | pass  78.5%
  rev    1.0% | pass  37.6%
  cut    1.1% | pass  61.1%
  dbl   10.6% | pass  61.3%
  in7    7.5% | pass  71.3%

C. By gap since last seen:
  gap   1- 10:  10.4% of results | pass  68.3%
  gap  11- 30:  16.2% of results | pass  40.8%
  gap  31- 60:  18.8% of results | pass  41.6%
  gap  61-100:  18.2% of results | pass  44.9%
  gap 101-200:  22.9% of results | pass  48.3%
  gap 201-999:  13.6% of results | pass  27.1%

D. Per set pass rate:
  S01 48.3 S02 46.9 S03 44.2 S04 45.3 S05 43.9 S06 44.2 S07 46.5 S08 43.2 S09 43.1 S10 46.3 S11 43.4 S12 43.7 S13 45.9 S14 45.0 S15 43.8 S16 49.0 S17 43.0 S18 43.9 S19 42.9 S20 42.4 S21 43.6 S22 46.9 S23 43.7 S24 48.3

E. Pass after pass 44.1% | after miss 44.7%

F. One-number swap into place 40 (learn = Sets 1-12, prove = Sets 13-24); rate of the swapped number vs place 40:
  EP repeat              learn  -76 (72/148) | prove  -43 (59/102) z -3.39
  reverse                learn  -32 (181/213) | prove  +11 (159/148) z +0.63
  cut                    learn  -10 (132/142) | prove  -14 (109/123) z -0.92
  rev-cut                learn  -22 (175/197) | prove  +22 (195/173) z +1.15
  place 41               learn  -31 (285/316) | prove  +37 (286/249) z +1.60
  follower top outside   learn  -42 (235/277) | prove  -35 (189/224) z -1.72
  last-100 top outside   learn  -55 (261/316) | prove   -6 (243/249) z -0.27
  longest absent         learn  -50 (226/276) | prove   -9 (201/210) z -0.44
  OPS-4 #1 outside       learn  -44 (235/279) | prove   +5 (226/221) z +0.24
  OPS-4 #1-2 outside     learn  -78 (409/487) | prove  +28 (392/364) z +1.02

Rule: adopt a swap only if it gains on learn AND proves z >= +2 on 13-24.
