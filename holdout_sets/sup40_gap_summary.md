# SUPREME-40 gap deep dive (2026-11-30)

1. Miss profile (tools/sup40_miss_profile.py, sup40_miss_profile.md): 30,926 missed rounds.  Missed results sit
   evenly at ranks 41-80 (~10% per 10 places, = chance) and on every one of the 23 old features look the same as
   the other numbers ranked 41-100 (lift ~1.00).  Cause: the old features had nothing left to tell them apart.
2. New operations (tools/sup40_extra_build.py, code shared in tools/supreme10.efeats): 17 features - EP->number
   op frequency in the chart's own history (all / 300 / 100, tens-op, units-op), lag-2 ops + follower, same
   column 7 back (count, tens, units, column op), tens / units gap + count 30, family count 30 / 100.
3. Learn (Sets 1-12, 2-fold, sup40_gap_results.md): all new ops best, 42.57% -> 43.35%; every group helped;
   bigger trees hurt.  Prove (train 1-12 -> 13-24): 43.78% -> 44.18%, z +1.18 (right way, short of +2).
4. All 24 sets, 4 folds (sup40_gap_allfolds.md): 43.47% -> 44.41%, z +4.13, all 4 folds up; Sets 13-24 with
   18-set training z ~+3.05.  Per day of 24: 10.57 -> 10.81, days 12+ 291 -> 332, best day 19, 18+ on 2 of 846.
5. Implemented for SUPREME-40 only (tools/supreme40_model.pkl, supreme10.top40).  SUPREME 10 with the new
   features was mixed on Sets 13-24 (12.09 -> 11.92%), so SUPREME 10 / KING-20 keep the old model.
