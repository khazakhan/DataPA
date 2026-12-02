# New charts: the lot and the rule (2026-12-02, written BEFORE any new chart was scored)

- Never-seen charts: [2, 3, 4, 5, 6, 11, 12, 13, 14, 15, 16, 18, 19, 20]. Old charts (learn only): 1, 8, 9, 10, 17. Chart 7 excluded (start of Sets 13 / 24).
- Lot: random.Random('867c2e8b').sample(fresh, 10)  (seed = the last commit hash before the lot).
- **LOCKED TEST (10): [2, 3, 11, 12, 13, 14, 15, 16, 18, 19]** = 13724 rounds.
- **LEARN: [1, 4, 5, 6, 8, 9, 10, 17, 20]** = 14128 rounds.

## Candidates (same 4-model SUPREME-40 team recipe, live code and settings)
- A: retrained on Sets 1-24 + 27-29 + LEARN charts.
- B: as A, with the "same column" features of efeats taken from the true chart width (rows padded to 7; now wrong for 5 / 6 column charts).
Only ONE goes to the locked test: the better one on 4 folds of Sets 1-24 + LEARN (every chart scored by a model that did not see it).

## Decision (locked test, scored once, size 40 numbers, against the live model frozen at this commit)
- Paired z >= +2 AND better on at least 6 of the 10 charts -> better; ask the user before it goes live.
- z <= -2 -> worse, closed.  Between -> NOT DECIDED, live stays.
- The slow chart learner (.003) is reported beside it, description only.
- Rates per chart type (repeat rate) are description only.  Charts 13 / 14 / 15 almost never repeat and may score high for that reason; results are shown with and without them.

## Amendment 1 (2026-12-02, still before any scoring)
Charts 21, 22, 23 arrived after the lot: LEARN only.  Chart 22 rows 1-58 = rows 214-271 of locked test chart 18, so they are cut from chart 22.  The locked test list is unchanged.

## Amendment 2 (2026-12-02, still before any scoring; strict 4-piece leak check of all charts v each other and v Sets 1-29)
- Locked chart 12: rows 1-43 are Set 27 material -> history only, NOT scored.  Locked test list unchanged.
- Locked chart 13: rows 1-43 were already cut.  Chart 15 rows 1-7 share pieces only with those cut rows.
- LEARN rounds not used for training: 20 rows 1-56 (= Set 27), 23 rows 1-55 (= Set 18), 24 rows 239-290 (= Set 17), 25 rows 1-64 (= charts 8, 9, 12, Set 27; cut), 26 rows 1-116 (= chart 21 and a scrambled head; cut), 27 rows 1-41 (scrambled, pieces of 12 / Set 27).
- Charts 24-28 arrived after the lot: LEARN only.  Before training the same check is run again; any learn row with a 4-piece of a locked chart is dropped.

## Amendment 3 (2026-12-02, still before any scoring)
Charts 29 and later are RESERVE: saved untouched, not built, not trained on, not scored in this test.  They can serve a later test after a leak check.
If any further 4-piece overlap of a locked chart with Sets 1-29 or a training chart is found by the final check, the training side is dropped, or (Sets 1-29) the locked rows are not scored.

## Amendment 4 (2026-12-02 12:50, before any scoring; to finish the same day)
- The choice A or B is made with ONE fast model per fold (300 trees, lr 0.05, the live team's C settings), not the full team; the full 4-model team is then trained only for the chosen candidate.  Locked charts are not used for the choice.
- Learn charts go to folds by their order (1st -> fold 0, 2nd -> fold 1 ...); every learn chart is scored by a model that did not see it.
- The automatic leak check (tools/sup40_newcharts_final.py, step 1) replaces the hand list of amendment 2: any LEARN row with a 4-piece also in Sets 1-29 or a LOCKED chart is not trained on; any LOCKED row with a 4-piece also in Sets 1-29 is not scored.
- The slow chart learner is NOT reported (its code needs the old caches); description only, so the decision does not change.
- Everything runs by itself after the build (tools/sup40_newcharts_run.sh); the result is committed; nothing goes live without the user.

## Amendment 5 (2026-12-02 14:05, before the locked charts are scored): FOLLOWER LOGIC test (user's idea)
Rule in the docstring of tools/follower_test.py: after EP, rank numbers by how often they followed EP in the chart's past; top 1 / 4 / 10.
Main: top 4 on the 10 LOCKED charts, PASS = z >= +2 v 4% AND above 4% on at least 6 of 10.  Report only: changes nothing on the page.
Code check done on LEARN charts 1, 4, 5, 6 only (7,110 rounds): top 4 3.81% (z -0.81), FAIL - the locked charts were not looked at.
Runs by itself after the main locked scoring (tools/follower_run.sh); result committed.
