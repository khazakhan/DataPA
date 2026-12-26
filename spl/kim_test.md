# 🪔 KUBER-INDRA-MAYA – fair test (2026-12-26)

9 khatri555.com charts (Kuber / Indra / Maya – Morning, Day, Night), read from the site's own result API (the feed khatri555.com/charts shows).
Indra + Maya: ~830 results each (from Sep 2024); Kuber: ~110 each (from 7 Sep 2026, young charts).
Data checks: no copied stretches, no chart copies another (same-day equality ~1%), one half result (Indra Day 21 Jan 2026 `130-4*`) = closed.

**Method:** newest 150 results of each Indra/Maya chart and newest 45 of each Kuber chart held out (1,035 rounds). Before each round the
history was cut and the page was run (DataProcessing.py in 4 isolated copies, rrr_records reset every run). No model saw these charts.
Tools: tools/kim/worker.py (page runs), tools/kim/oc_test.py, tools/kim/score.py; per-round results spl/kim_test_rounds.json.

| method (40 numbers) | passed | rate | z v 40% | older half | newer half |
|---|---|---|---|---|---|
| **SUPREME-40 (page)** | **531 of 1034** | **51.35%** | **+7.5** | 50.6% | 52.1% |
| Team A | 488 of 1034 | 47.20% | +4.7 | 48.8% | 45.6% |
| VOTE 40 | 456 of 1034 | 44.10% | +2.7 | 47.1% | 41.1% |
| plain frequency 40 | 457 of 1035 | 44.15% | +2.7 | 45.5% | 42.8% |

SUPREME-40 v Team A head to head: SUPREME-only hits 149 v Team A-only 106 (sign z +2.69); better on 7 of 9 charts; won BOTH halves -> chosen.
(On the 15 Mangal charts Team A won - each family of charts is tested on its own.)

| OC 4x4 / panna | rate | chance | older / newer |
|---|---|---|---|
| **OC 4x4, KK-OC4x4RGUN 24-set model** | **19.13%** (198/1035, z +2.7) | 16% | 21.1 / 17.1 |
| OC 4x4, Mangal-trained model | 15.27% (z -0.6) | 16% | – NOT used |
| frequency grid (4 commonest digits a side, last 150) | 18.36% | 16% | 17.4 / 19.3 |
| OPEN / CLOSE digit in the 4 | 44.6% / 44.6% | 40% | |
| **PANNA 12+12, KK-PANNA table** | **7.54% open / 7.05% close** | 5.45% | 8.7 / 6.4, 7.2 / 6.9 |
| PANNA, Mangal table | 7.34 / 7.15 | | |
| PANNA, own-chart table | 7.15 / 6.86 | | |

Honest: the OC 4x4 edge here is small (newer half 17.1%, close to the frequency grid) - shown, never called strong.

| chart | SUPREME-40 | Team A | OC 4x4 | tested results |
|---|---|---|---|---|
| Kuber Morning | 56.8% | 59.1% | 26.7% | 45 |
| Kuber Day | 48.9% | 26.7% | 20.0% | 45 |
| Kuber Night | 37.8% | 37.8% | 11.1% | 45 |
| Indra Morning | 60.7% | 56.0% | 21.3% | 150 |
| Indra Day | 50.7% | 46.7% | 20.7% | 150 |
| Indra Night | 56.0% | 50.7% | 16.0% | 150 |
| Maya Morning | 44.7% | 46.7% | 18.0% | 150 |
| Maya Day | 44.7% | 41.3% | 16.7% | 150 |
| Maya Night | 54.7% | 47.3% | 22.0% | 150 |

~51% means about 4-5 of the 9 charts pass on an average day; any single day can be far lower. Kuber numbers rest on 45 results each - loose.
Live: tools/kim_mail.py (state spl/kim.json), nightly after SHUBHODAYAM-MANGALAM.
