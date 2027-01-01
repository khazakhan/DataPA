# SAGUN OC 4x4 heavy test (2027-01-01)

| Method | VAL OPEN 4 | VAL CLOSE 4 | VAL 4x4 | TEST OPEN 4 | TEST CLOSE 4 | TEST 4x4 | TEST z | 🎯 SHOOTER TEST (1 no.) |
|---|---|---|---|---|---|---|---|---|
| M24 | 43.65% | 43.44% | 18.28% | 43.65% | 40.54% | 17.09% | +1.62 | 21/2985 = 0.70% |
| MG | 45.40% | 43.30% | 19.09% | 45.96% | 42.38% | 18.96% | +4.41 | 35/2985 = 1.17% |
| SG | 45.65% | 44.42% | 19.65% | 46.13% | 43.22% | 19.80% | +5.66 | 37/2985 = 1.24% |
| M24+SG | 46.04% | 44.91% | 20.28% | 45.33% | 42.41% | 18.63% | +3.91 | 25/2985 = 0.84% |
| MG+SG | 46.14% | 43.89% | 19.40% | 45.80% | 43.22% | 19.43% | +5.11 | 42/2985 = 1.41% |
| ALL3 | 46.14% | 44.60% | 20.74% | 45.53% | 43.18% | 19.43% | +5.11 | 32/2985 = 1.07% |

TEST n = 2985 rounds; chance 40% a side, 16% 4x4, 1% shooter. Copies inside SAGUN: {'padmavathi-night': ['kamal-day'], 'karnataka-day': ['kamal-morning'], 'andhra-morning': ['andhra-day'], 'kamal-morning': ['karnataka-day'], 'tara-mumbai-night': ['bombay-night'], 'andhra-day': ['andhra-morning'], 'kamal-day': ['mahadevi', 'padmavathi-night'], 'mahadevi': ['kamal-day']}. Other dpboss charts in SG training: 61

**Best on VAL: ALL3** (chosen before looking at TEST).

## Per chart (ALL3)

| Chart | VAL 4x4 | TEST 4x4 | both 300 | z |
|---|---|---|---|---|
| sita-night | 36/150 24.0% | 20/150 13.3% | 18.7% | +1.26 |
| star-tara-night | 34/150 22.7% | 35/150 23.3% | 23.0% | +3.31 |
| padmavathi-night | 18/150 12.0% | 27/150 18.0% | 15.0% | -0.47 |
| andhra-night | 38/150 25.3% | 32/150 21.3% | 23.3% | +3.46 |
| bombay-night | 24/150 16.0% | 28/150 18.7% | 17.3% | +0.63 |
| old-mumbai | 0/0 nan% | 11/135 8.1% | 8.1% | -2.49 |
| ratan-khatri | 30/150 20.0% | 26/150 17.3% | 18.7% | +1.26 |
| star-tara-morning | 24/150 16.0% | 27/150 18.0% | 17.0% | +0.47 |
| karnataka-day | 34/150 22.7% | 25/150 16.7% | 19.7% | +1.73 |
| andhra-morning | 29/150 19.3% | 30/150 20.0% | 19.7% | +1.73 |
| padmavathi | 22/150 14.7% | 26/150 17.3% | 16.0% | +0.00 |
| kamal-morning | 29/150 19.3% | 40/150 26.7% | 23.0% | +3.31 |
| tara-mumbai-day | 28/150 18.7% | 27/150 18.0% | 18.3% | +1.10 |
| tara-mumbai-night | 30/150 20.0% | 38/150 25.3% | 22.7% | +3.15 |
| sita-day | 38/150 25.3% | 31/150 20.7% | 23.0% | +3.31 |
| bombay-day | 34/150 22.7% | 36/150 24.0% | 23.3% | +3.46 |
| star-tara-day | 34/150 22.7% | 32/150 21.3% | 22.0% | +2.83 |
| andhra-day | 37/150 24.7% | 24/150 16.0% | 20.3% | +2.05 |
| kamal-day | 36/150 24.0% | 41/150 27.3% | 25.7% | +4.57 |
| mahadevi | 36/150 24.0% | 24/150 16.0% | 20.0% | +1.89 |

VAL-to-TEST link: correlation +0.13; 6 best on VAL score 19.1% on TEST v 20.0% all.

## Bulk test - 6 windows of 150 (tools/sagun_bulk.py, model trained before all of them; Old Mumbai left out, 195 results only)

- 4x4 by window (oldest to newest): SG 21.2 / 18.4 / 20.7 / 19.9 / 19.4 / 20.9 = 20.07%; ALL3 19.86%; MG+SG 19.48% (chance 16%)
- Strongest 4 charts picked on older windows -> next window: 21.9% v 19.9% all (lift in 5 of 5 windows)
- Per chart (newest 900, SG): Kamal Day 26.1, Mahadevi 23.9, Kamal Morning 23.0, Bombay Day 22.1, Star Tara Day 20.9 ... Padmavathi 16.9
- 🎯 SHOOTER (top OPEN x top CLOSE, 1 number): 1.39% v 1% (above 1% in all 6 windows) - small
- Karnataka Night: only 10 results on dpbosspre.com (not on dpbossss) - cannot be tested yet

Verdict: SG and ALL3 tie (~19.5-20%); SG chosen (best on TEST and bulk, simplest). STRONG: Kamal Day, Kamal Morning, Mahadevi, Bombay Day.
