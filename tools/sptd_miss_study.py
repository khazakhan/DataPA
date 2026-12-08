"""SPECIAL SET TARA DP miss study (user 2026-12-08: 'check missed, how can we fill these gaps, think deeply').
Fair setting of sptd_test.py (last 150 of each new chart held out, model trained without them).  For every held-out round
stores the model's full order + other orders (most frequent, last 100, follower, gap, OPEN/CLOSE digit) and the result,
so misses can be studied and gap-fill rules tested.  Writes ~/.cache/datascinceanal/sptd_miss.pkl.  Usage: python3 tools/sptd_miss_study.py"""
import os, sys, glob, pickle, collections, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from spl_model import feats, load
from sklearn.ensemble import HistGradientBoostingClassifier
K = 150
def copied(seq):
    seen = set(); d = 0
    for i in range(len(seq) - 6):
        w = tuple(seq[i:i + 7]); d += w in seen; seen.add(w)
    return d > 0
rng = np.random.default_rng(7); Xd, yd, TEST = [], [], {}
for f in sorted(glob.glob('spl/charts/dp_*.txt')) + sorted(glob.glob('spl/charts/tr_*.txt') + glob.glob('spl/charts/p2_*.txt')):
    c = os.path.basename(f)[:-4]; seq = load(f); new = not c.startswith('dp_')
    if len(seq) < (K + 200 if new else 300) or copied(seq): continue
    cut = len(seq) - K if new else len(seq)
    if new: TEST[c] = []
    for t, X in feats(seq):
        if t >= len(seq): break
        if t < cut:
            if rng.random() < (0.5 if new else 0.15): Xd.append(X); yd.append(np.arange(100) == seq[t])
        else: TEST[c].append((t, X))
m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=500, random_state=1).fit(np.vstack(Xd), np.concatenate(yd))
OUT = []
for c, rounds in TEST.items():
    seq = load(f'spl/charts/{c}.txt')
    for t, X in rounds:
        h = seq[:t]; y = seq[t]; p = m.predict_proba(X)[:, 1]
        OUT.append({'c': c, 't': t, 'y': y, 'p': p.astype(np.float32), 'h': np.array(h[-400:], np.int16), 'n': t})
pickle.dump(OUT, open(os.path.expanduser('~/.cache/datascinceanal/sptd_miss.pkl'), 'wb'))
print('rounds', len(OUT))
