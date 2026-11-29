"""PER-SET SCRIPT test (user 2026-11-29 'for each set one separate script ... test it for 200 rounds ...
strong 20 numbers').  For every one of the 24 sets: a model built ONLY from that set's own earlier rounds
(same features and trees as tools/supreme10.py) picks 20 numbers for each of the set's LAST 200 rounds
(walk-forward split: trained on rounds before the 200, never on them).  Compared on the same 200 rounds with
the general 👑 SUPREME-KING-20 model trained on the OTHER 23 sets.  Chance = 20%.
Usage: python3 tools/perset_study.py <sup.npz>"""
import sys, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
Z = np.load(sys.argv[1]); X, y, K, RID = Z['X'], Z['y'], Z['k'], Z['rid']
mk = lambda leaf: HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=leaf,
                                                 l2_regularization=1.0, early_stopping=True, validation_fraction=0.15, random_state=0)
def top20(m, Xs):
    p = m.predict_proba(Xs)[:, 1].reshape(-1, 100); return np.argsort(-p, axis=1, kind='stable')[:, :20]
print('| Set | own rounds for training | per-set script, last 200 | general KING-20 (other 23 sets), same 200 |\n|---|---|---|---|')
HP = {}; HG = {}
for k in range(1, 25):
    rows = np.unique(RID[K == k]); test = rows[-200:]; train = rows[:-200]
    tr = np.isin(RID, train); te = np.isin(RID, test)
    ys = y[te].reshape(-1, 100)
    mp = mk(500).fit(X[tr], y[tr]); tp = top20(mp, X[te])
    mg = mk(2000).fit(X[K != k], y[K != k]); tg = top20(mg, X[te])
    hp = ys[np.arange(len(ys))[:, None], tp].sum(1) > 0; hg = ys[np.arange(len(ys))[:, None], tg].sum(1) > 0
    HP[k] = hp; HG[k] = hg
    print(f'| {k:02d} | {len(train)} | {hp.sum()} = {100*hp.mean():.1f}% | {hg.sum()} = {100*hg.mean():.1f}% |', flush=True)
P = np.concatenate(list(HP.values())); G = np.concatenate(list(HG.values()))
w = int((P & ~G).sum()); l = int((G & ~P).sum())
print(f'| **All 24** | | **{P.sum()} = {100*P.mean():.2f}%** | **{G.sum()} = {100*G.mean():.2f}%** |')
print(f'\nPaired (per-set vs general): per-set-only {w}, general-only {l}, z = {(w-l)/np.sqrt(max(w+l,1)):.2f}.  Chance 20%.')
for nm, H in (('per-set', HP), ('general', HG)):
    days = [sum(H[k][-b] for k in H) for b in range(1, 201)]
    blk = [sum(H[k][200 - 7 * b:200 - 7 * (b - 1)].any() for k in H) for b in range(1, 29)]
    print(f'{nm}: sets passing per day (of 24, last 200 days) avg {np.mean(days):.2f}, max {max(days)}, days with 12+: {sum(d >= 12 for d in days)}; '
          f'per 7-block avg {np.mean(blk):.1f}, blocks with 12+: {sum(b >= 12 for b in blk)} of 28')
