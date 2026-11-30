# Number prediction: how it is structured, standard logic, and what this project built (2026-11-30)

## 1. How the data is structured
- A chart = one long sequence of two-digit results 00-99, written 7 per row (one row per week, one column per weekday);
  `**` = no result that day.  Each result has a tens digit (OPEN) and a units digit (CLOSE).
- Prediction question: given everything up to now, which numbers are most likely next.  Chance for a list of N numbers = N%.

## 2. Standard logic used across sources

| # | Standard approach | What it does | Known strength / weakness | Built here |
|---|---|---|---|---|
| 1 | **Randomness tests first** (NIST SP 800-22: frequency, runs, serial / pattern tests; chi-square) | Checks whether there is any structure at all before modelling | If a sequence passes, no model can beat chance on it | NEW today: tools/randomness_tests.py (section 3) |
| 2 | **Frequency (hot / cold) counts** | Numbers seen often recently are ranked up (or down) | Weak; "due" numbers are the gambler's fallacy, streaks the hot-hand illusion | count 10/30/100/300 features in SUPREME |
| 3 | **Gap (overdue) analysis** | Time since a number / digit last appeared | No value if draws are independent | gap, tens gap, units gap features |
| 4 | **Transition / Markov models** | Probability of next state given the last one (or two) | Works only if consecutive results depend on each other | EP / ROOT followers, op frequency, digit Markov (tested 2026-11-30, failed prove) |
| 5 | **Digit transforms (chart operations)** | Cut (+5), reverse (XY->YX), steps +-1 / +-2, families of related numbers | Turns 100 numbers into a few families; only useful if transforms repeat more than chance | EP / ROOT ops, cut, reverse, families, OPEN x CLOSE grid, FFF-40 |
| 6 | **Positional / calendar effects** | Same weekday column, same position | Only if the source has a weekly rhythm | same column 7 back (in SUPREME-40), weekday column (failed) |
| 7 | **Machine learning on features** | Trees / boosting combine all of the above | Finds small real edges; overfits easily | SUPREME 10 / KING-20 / SUPREME-40 (gradient-boosted trees, 4-model team) |
| 8 | **Ensembles** | Average different models | Lowers noise | 4-model team (passed prove) |
| 9 | **Walk-forward validation** | Model sees only the past when predicting | Prevents look-ahead leakage | every test here; audit 2026-11-30 confirmed no future leak |
| 10 | **Hold-out / learn-prove split** | Choose on one part, judge on unseen part | Prevents fooling ourselves | Sets 1-12 learn, 13-24 prove; unseen-set folds |
| 11 | **Multiple-testing correction** (White's Reality Check, Romano-Wolf) | Adjusts for trying many ideas on the same data | Without it the best of many ideas looks too good | NOT done formally yet - see section 5 |

## 3. Randomness tests on the 24 sets (tools/randomness_tests.py, holdout_sets/randomness_tests.md)
144 tests (6 per set): **37 below p 0.01** where chance alone expects 1.4 -> the sets are **not pure chance**.
Where the structure is:
- **Tens -> next tens dependence + runs** in Sets 03, 04, 07, 10, 13, 16, 22, 24 - the same sets whose repeat rate is very
  low (0.1-0.5% vs 1%): these charts avoid repeating themselves (a number / tens right after itself is rare).
- **Uneven number / digit frequencies** in Sets 02, 07, 09, 11, 14, 17 (some digits come up more often over the whole chart).
- Sets 05, 08, 12, 15, 19, 20, 23 pass every test (look like pure chance).
Meaning: the structure is real but small - mostly "what NOT to expect next" (avoid the repeat) and long-run digit
preferences.  That is exactly what SUPREME-40 already uses (repeat rate, tens op on EP, counts), and why it reaches
44.7% instead of 40%, but not much more.

## 4. What the evidence says, in short
- Where results are independent draws, every method (frequency, gap, Markov, ML) stays at chance; claims otherwise are
  anecdotes or untested.
- Where a source has structure (here: repeat avoidance, digit preferences), models gain a few points - real, small.
- The common errors to avoid: gambler's fallacy ("due" numbers), hot-hand illusion (streaks), testing on the same data
  used to choose, and trying many ideas without a multiple-testing correction.

## 5. Missed so far (to do)
1. **Reality Check for the prove set**: about 10 ideas were judged on Sets 13-24; a bootstrap Reality Check over all of
   them would give an honest p-value for the two live gains.
2. **Per-set structure flags**: the randomness tests split the sets into "structured" and "chance-like"; reporting
   SUPREME-40 pass rates separately for the two groups would show where the edge lives.

## Sources
- NIST SP 800-22 Rev 1a, statistical test suite for random sequences: https://nvlpubs.nist.gov/nistpubs/legacy/sp/nistspecialpublication800-22r1a.pdf
- NIST guide to the statistical tests: https://csrc.nist.gov/projects/random-bit-generation/documentation-and-software/guide-to-the-statistical-tests
- Discrete-time Markov chain: https://www.wikipedia.org/wiki/Discrete-time_Markov_chain
- Hot-hand fallacy (Gilovich, Vallone, Tversky 1985; Miller and Sanjurjo revision): https://www.wikipedia.org/wiki/Hot-hand_fallacy
- Hot hand and gambler's fallacy, two faces of subjective randomness: https://cris.bgu.ac.il/en/publications/the-hot-hand-fallacy-and-the-gamblers-fallacy-two-faces-of-subjec/
- White (2000), A Reality Check for Data Snooping, Econometrica: https://econometricsociety.org/publications/econometrica/browse/2000/09/01/reality-check-data-snooping
- Sullivan, Timmermann and White (1999), data-snooping in technical rules: https://bashtage.github.io/kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Sullivan_Timmermann_White.pdf
- How to test for randomness (practical overview): https://medium.com/swlh/how-to-test-for-randomness-d6891dcd4c07

## 6. How the source's results are formed (added 2026-11-30; result structure only)
- Each side is a 3-digit panna; its digit sum mod 10 is the single digit (OPEN first, CLOSE second); jodi = OPEN digit
  then CLOSE digit = the 00-99 number in our charts.  Related operations: berij = (tens + units) % 10, farak = (tens - units) % 10.
- 220 pannas (120 all-different, 90 one repeat, 10 all-same) and exactly 22 pannas per digit 0-9: the design makes every
  digit and every jodi equally likely.  Any edge can only come from how results are actually produced (section 3).
- Berij / farak on the 24 sets: same berij next time 10.53%, same farak 10.55% (chance 10%) - tiny.
- Applied to SUPREME-40 (tools/sup40_berij_test.py, holdout_sets/sup40_berij_results.md): learn 43.30% vs 43.35% (down),
  prove 44.61% vs 44.18% (z +1.72) -> fails the rule (learn must be up and prove z >= +2); not implemented.
- Sources: https://www.wikipedia.com/wiki/Satta_Matka ; https://filmdaily.co/lifestyle/satta-matka-game/ ;
  https://possible11.com/blog/satta-matka-number-charts-mathematics-panels-and-jodis/
