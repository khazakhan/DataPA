# Reserve confirmation of the new SUPREME-40 team A (2026-12-02, written BEFORE any reserve chart is scored)

- Why: team A passed the locked test (46.17% v 44.77%, z +3.76) but most of the gain came from charts 13 / 14 / 15; the user's
  24 sets are normal charts, so team A must also hold on more unseen charts before it goes live (user said yes: "start").
- Charts: reserve charts 29-43, as pasted, cleaned the same way for all: any row holding 4 results in a row already seen in
  Sets 1-29, new charts 1-28 or an EARLIER row of the reserve (also inside the same chart) is cut; '248', single digits,
  'xx' and empty cells -> **.  Kept: 15 charts, 13,485 rounds (29: 531 results, 30: 1114, 31: 387, 32: 1335, 33: 1273,
  34: 985, 35: 1369, 36: 1259, 37: 1246, 38: 1059, 39: 1055, 40: 1043, 41: 598, 42: 290, 43: 691).
- Scored ONCE: live team (tools/supreme40_model.pkl as committed) v team A (trained today, not changed since), top 40.
- DECISION: GO LIVE with team A if it holds the result at least as often as live on all reserve rounds together (z >= 0);
  otherwise live stays.  Reported first as passes per day over 24 sets.
- Runs by itself after the build (tools/sup40_reserve_run.sh); result committed to holdout_sets/reserve_results.md.

## Amendment 1 (2026-12-02 18:45, before the reserve charts or this test are scored)
The university judges Sets 1-24 only, so team A must also not be worse there.  Fair test: 4-fold hide-and-test on Sets 1-24
(tools/sup40_teamA_24fold.py): team A recipe trained on the other 18 sets + Sets 27-29 + all LEARN charts, scored on the
hidden 6; live = the live team's own 4-fold scores on the same folds (44.72%).
**NEW GO-LIVE RULE: team A goes live only if BOTH hold: reserve charts z >= 0 AND Sets 1-24 z >= 0.**  Otherwise live stays.
(The reserve runner's own line "GO LIVE" therefore means only that the reserve condition is met.)
Runs by itself after the reserve test (tools/sup40_teamA_24fold_run.sh); result committed to holdout_sets/teamA_24fold_results.md.
