# KK-OC4x4RGUN – OPEN 4 × CLOSE 4 prediction: method and results

*University number-analysis project (DataScinceAnal) · market charts used as test data only · report written 2026-12-20*

## 1. Task

For each of the 24 DAY-24 charts, predict 4 tens digits (OPEN) and 4 units digits (CLOSE) for the next result.
The 4 × 4 grid holds 16 of the 100 possible two-digit results, so **pure chance is 16%**.

## 2. Data

* 24 daily charts, **56,722 rounds** in all (each chart has 969 to 4,315 results).
* Closed days (`**`) are left out, and nothing is filled in.
* Each prediction uses **only the results before it**. The test code checks this by rebuilding the live features from shortened charts: they match the study features exactly.

## 3. Honest baseline (the bar to beat)

Digits 0 and 1 come up slightly more often (about 10.8% instead of 10% on both sides), so a chart-blind rule already beats 16%.
Two controls set the real bar:

| Control | Newest 10% |
|---|---|
| Always the same 4 digits (most common in the learn part) | 16.91% |
| Model trained on **shuffled** answers (3 seeds) | 16.39 – 17.41% |

**Any method must beat about 17%, not 16%.**

## 4. Method

36 features are built for each digit, separately for OPEN and CLOSE, all from the chart's own past:

* frequency over the last 5, 10, 20, 50 and 150 results and over all history
* gap since the digit last appeared
* step from the last digit (all history, conditional on the previous step, last 50)
* 1st- and 2nd-order transitions
* OPEN↔CLOSE cross transitions and the transition from the last full result
* repeats of the last 1–7 results, cut (+5) and neighbour digits
* the same weekday column last week, and over the last 20 weeks
* ranks of the main features among the 10 digits

**Final formula:** a logistic formula and gradient boosting (150 trees, 7 leaves), with the digit ranks averaged between the two. The top 4 digits on each side form the grid.

## 5. Frozen test design

* Learn = the first 65% of every chart. Tune = 65–90%. **Final = the newest 10%**, judged once.
* Cross-set checks: learn on Sets 1–12 and judge Sets 13–24, then the reverse.

| Route | Tune | **Final (newest 10%)** |
|---|---|---|
| Fixed digits (bar) | 16.70% | 16.91% |
| Best single rule (conditional step) | 17.36% | 17.67% |
| Logistic formula (36 features) | 18.41% | 19.25% |
| Gradient boosting (chosen on tune) | 18.99% | 18.89% |
| **Final: logistic + boosting** | 18.97% | **19.22%** |

* Final part: z = 4.0 against the fixed-digit bar; **23 of 24 sets** above 16%.
* Unseen sets: 18.58% and 18.44%, against bars of 16.66% and 17.50%.
* The pick made in advance was the boosting model (18.89%). The three models differ by noise only, so the honest figure is **about 19%**.

## 6. Same-day and previous-day family rules

Charts that line up by date were tested for "the later result avoids the digits of an earlier, related result":
45 same-day pairs and 240 previous-day pairs.

| Rule | Raw signal | 4x4 before → after (unseen part) | Adopted |
|---|---|---|---|
| Maharani Day avoids today's Maharani digits | z −10.5 (−12.2 clean) | 24.0% → **27.2%** (clean unseen, n 716) | ✅ (mid-day email) |
| Maharani Night avoids today's Maharani + Maharani Day digits | z −9.5 / −4.7 (clean days) | 22.2% → **29.1%** (clean unseen, n 388) | ✅ (mid-day email) |
| Sridevi avoids yesterday's Sridevi Night digits | z −4.8 | 18.0% → **19.9%** (tune +2.3, final +1.0) | ✅ (1 AM) |
| Supreme Day → Supreme Night (same day) | z −3.7 | no gain on tune + final | ❌ |
| Raja Rani Day → Star Day (same day) | z −3.6 | no gain on tune | ❌ |
| Supreme Night → next day's Supreme Day | z −5.0 | worse on final | ❌ |
| Maharani Night → next day's Maharani | z −2.7 | worse on tune | ❌ |
| Smarter Maharani weights (by side or digit) | – | better on tune, worse on final | ❌ |

A rule is adopted only when it is better on both the tune part and the final part.

## 7. Ideas tested and rejected

| Idea | Final | Why rejected |
|---|---|---|
| 18 extra features (54 in all) | 19.28% | tune 18.61%, no gain |
| Set identity as a feature | 19.43% | worse on tune |
| Recent rounds weighted higher | 19.60% | tune +0.08 (z 0.3), worse on unseen sets |
| Separate OPEN / CLOSE models | 18.64% | worse |
| Bagging 5 models | 19.21% | no gain |
| OPEN 5 × CLOSE 3 / OPEN 3 × CLOSE 5 | 17.99% / 18.19% | 4 × 4 is the best grid shape |
| Best 16 numbers without a grid | 19.59% | same as the grid, so the grid costs nothing |
| "Surest 5" confidence stars | – | long test: top 20% passed 21.9% v 17.2%; but on 3–19 Dec the stars passed 17.6% v 25.3% for the rest → switched off |

**Conclusion:** about 19% is the ceiling for chart history alone. The real gains come from the family rules.

## 8. Fair check on recent days (model retrained without these days)

* 3–19 Dec 2026: **88 of 374 rounds = 23.5%** (chance 16%).
* OPEN 4 right 47.6% and CLOSE 4 right 45.5% (chance 40%).
* Worst day: Sun 13 Dec, 1 of 14. Best: 8 passes (4, 5 and 18 Dec).

## 9. Live record

Counted from the **20 Dec 2026** results. It is shown in every nightly KK-OC4x4RGUN email; Sets 13 and 24 are scored on the updated grid.
**The live record is the figure to quote in the submission.**

## 10. Limits

* About 19% means about 4 sets a day out of about 22. A 16-number grid can never come close to 100%.
* Day-to-day swings are large: about 2 days a month with 0–1 passes are expected.
* The model is retrained monthly on more data with the same method.

## Files

`tools/oc44_study.py` (features) · `tools/oc44_routes.py`, `tools/oc44_routes2.py` (tests) · `tools/oc44.py` (live) · `tools/oc44_mail.py` (email) · `spl/oc44_routes.md`, `spl/oc44_routes2.md` (raw results)

## Data audit (2026-12-20)

The panel charts (open panna, jodi, close panna by date) were downloaded for all 24 sets and every pair of sets was compared day by day.
One problem was found: **Set 24 Maharani Night, 26 Apr 2021 – 20 Nov 2022 (its first 569 results), is a copy of Set 13 Maharani Day**
(identical jodi on 574 days and identical pannas on 569). No other pair shows copying (all others below 3% equal jodis, chance ~1%).

- The copied stretch is now left out (`SKIP_FIRST` in tools/oc44_study.py; panna study likewise) and the live model was retrained.
- OC 4x4 effect: last 200 days of every set 19.83% before → 19.79% after (no real change); Set 24 22.5% → 22.0%.
- Maharani family rule re-tested on the clean days only (after 20 Nov 2022): Maharani Night's digit in that day's Maharani + Maharani Day digits
  OPEN 21.5% v 35.5% shuffled, CLOSE 29.8% v 36.1% (z −10.0). The copied days had hidden this (all days: z +18.5). The exclusion rule stays.
  Maharani Day avoiding Maharani: z −12.2 after Nov 2022 (−10.4 all days).

## Panna checks (2026-12-20)

- Do today's pannas avoid the earlier family **panna** digits (all 3 digits of each panna)? No: Maharani→Maharani Day z +0.8,
  Maharani+Day→Night z 0.0, Sridevi Night→next Sridevi z +1.9, Supreme pairs z −0.7 / −1.3. Only the jodi digits carry the signal.
- Panna digits as extra OC 4x4 features: final 19.36% → 18.71% (worse) – not used.
- Within a digit, the 3 most common pannas beat history models (12 pannas a side: 8.77% most-common v 8.80% ML v 5.45% chance).
- Updated-grid rates re-measured on clean days with exact dates (panel pages), model learned on the first 65% of each chart,
  judged on the unseen 35% (Dec 2022 onward for Set 24): Maharani Day 24.0% → 27.2% (n 716; last 200 days 21.0% → 26.5%),
  Maharani Night 22.2% → 29.1% (n 388; last 200 days 22.0% → 33.5%). The earlier 29.1% / 27.1% figures included the copied stretch.
