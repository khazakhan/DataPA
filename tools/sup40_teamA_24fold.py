"""Team A on Sets 1-24, fair hide-and-test (rule: holdout_sets/reserve_rule.md, amendment 1, written before scoring).
4 folds (Sets 1-6 / 7-12 / 13-18 / 19-24): team A recipe (the live 4-model team settings) trained on the other 18 sets +
Sets 27-29 + all LEARN charts, scored on the hidden 6 sets.  Live = the live team's own 4-fold scores (same folds, trained
on the other 18 sets only; ~/.cache/datascinceanal/fullscan.npz, 44.72%).  Top 40, passes per day over the 24 sets.
Condition for team A to go live: not worse than live here (z >= 0) AND not worse on the reserve charts.
Usage: python3 tools/sup40_teamA_24fold.py <cache dir> <new dir> <out.md>"""
import sys, os, math, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
C, N, OUT = sys.argv[1:4]
src = open('tools/sup40_newcharts_final.py').read(); src = src[:src.index('# ---- 3.')]
g = {'__name__': 'x'}; sys.argv = ['x', C, N, OUT + '.prep.md']; exec(compile(src, 'final_prep', 'exec'), g)
X24 = np.hstack([g['X24'], g['E24']]); y, K = g['y'], g['K']; XN, yN = g['XN'], g['yN']; LA, LY = g['LA'], g['LY']
res = y.reshape(-1, 100).argmax(1); rk = K[::100]
L = pickle.load(open('tools/supreme40_model.pkl', 'rb')); P = np.load(f'{C}/fullscan.npz')['full_main']
live = P[0] / L['ma'] + P[1:].mean(0) / L['mc']; hl = (np.argsort(-live, 1, kind='stable')[:, :40] == res[:, None]).any(1)
base = dict(l2_regularization=1.0, early_stopping=True, validation_fraction=0.15); ha = np.zeros(len(res), bool)
out = open(OUT, 'w')
def say(s=''): print(s, flush=True); out.write(s + '\n'); out.flush()
say('# Team A on Sets 1-24 (4-fold hide-and-test, scored once)\n')
for q in range(4):
    te = np.isin(K, range(6 * q + 1, 6 * q + 7)); tr_r = np.isin(rk, range(6 * q + 1, 6 * q + 7))
    XT = np.vstack([X24[~te], XN, LA]); YT = np.concatenate([y[~te], yN, LY])
    A = HGB(max_iter=1500, learning_rate=0.02, max_leaf_nodes=31, min_samples_leaf=2000, random_state=0, **base).fit(XT, YT)
    Cs = [HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=ml, min_samples_leaf=msl, random_state=s, **base).fit(XT, YT)
          for s, ml, msl in ((1, 31, 2000), (2, 15, 4000), (3, 47, 1000))]
    sub = np.random.default_rng(0).choice(len(YT), 500000, replace=False)
    ma = A.predict_proba(XT[sub])[:, 1].mean(); mc = np.mean([m.predict_proba(XT[sub])[:, 1] for m in Cs], 0).mean()
    Xt = X24[te]; s = A.predict_proba(Xt)[:, 1].reshape(-1, 100) / ma + np.mean([m.predict_proba(Xt)[:, 1].reshape(-1, 100) for m in Cs], 0) / mc
    ha[tr_r] = (np.argsort(-s, 1, kind='stable')[:, :40] == res[tr_r, None]).any(1); say(f'fold {q + 1} of 4 done')
say('\n| Set | rounds | live | team A | only A / only live |\n|---|---|---|---|---|')
up = 0
for k in range(1, 25):
    m = rk == k; b, c = int((ha[m] & ~hl[m]).sum()), int((hl[m] & ~ha[m]).sum()); up += b > c
    say(f'| {k:02d} | {m.sum()} | {100*hl[m].mean():.2f}% | {100*ha[m].mean():.2f}% | {b} / {c} |')
b, c = int((ha & ~hl).sum()), int((hl & ~ha).sum()); z = (b - c) / math.sqrt(max(1, b + c))
say(f'| **all 24** | {len(res)} | {100*hl.mean():.2f}% | {100*ha.mean():.2f}% | {b} / {c} |')
say(f'\nPasses per day over the 24 sets: live {24*hl.mean():.2f}, team A {24*ha.mean():.2f} (chance 9.60).  z {z:+.2f}; team A ahead on {up} of 24 sets.')
say('\nSETS 1-24 CONDITION: ' + ('MET (team A not worse on Sets 1-24)' if z >= 0 else 'NOT MET (team A worse on Sets 1-24) - live stays'))
