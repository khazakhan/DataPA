"""SUPREME-40 last N days, set by set (user 2026-11-29: 'calculate SUPREME-40 passes for last 1, 2nd ... 7th
separately ... across 24 sets').  Each set scored by a model that never saw it (4 folds of 6 sets), same as
tools/best40_compare.py.  Day 1 = last result of every set.  Usage: python3 tools/supreme40_days.py <pkl> <npz> [N] [oof.npy]
(oof.npy = saved out-of-fold scores, e.g. the gap-fixed model from tools/sup40_gap_allfolds.py)"""
import sys, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); X, y, K = Z['X'], Z['y'], Z['k']
ND = int(sys.argv[3]) if len(sys.argv) > 3 else 7
n = len(D); rk = np.array([d['k'] for d in D]); P = np.zeros((n, 100), np.float32)
OOF = sys.argv[4] if len(sys.argv) > 4 else None
if OOF: P = np.load(OOF)
for q in ([] if OOF else range(4)):
    te = list(range(6 * q + 1, 6 * q + 7)); tr = ~np.isin(K, te)
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000,
                                       l2_regularization=1.0, early_stopping=True, validation_fraction=0.15, random_state=0).fit(X[tr], y[tr])
    ri = np.where(np.isin(rk, te))[0]; P[ri] = m.predict_proba(X[np.isin(K, te)])[:, 1].reshape(-1, 100)
res = np.array([d['res'] for d in D]); T = np.argsort(-P, axis=1, kind='stable')[:, :40]
print('| Set | ' + ' | '.join(f'Day {b}' for b in range(1, ND + 1)) + ' | passes |\n|---|' + '---|' * (ND + 1))
tot = np.zeros(ND, int)
for k in range(1, 25):
    ix = np.where(rk == k)[0]; cells = []; c = 0
    for b in range(1, ND + 1):
        i = ix[-b]; r = int(res[i]); hit = r in T[i]
        cells.append(f'✅ {r:02d} (#{list(T[i]).index(r) + 1})' if hit else f'❌ {r:02d}'); c += hit; tot[b - 1] += hit
    print(f'| {k:02d} | ' + ' | '.join(cells) + f' | {c}/{ND} |')
print('| **Sets passing of 24** | ' + ' | '.join(f'**{t}/24**' for t in tot) + f' | **{tot.sum()}/{24 * ND}** |')
print(f'\nTotal {tot.sum()}/{24 * ND} = {100 * tot.sum() / (24 * ND):.1f}% (chance 40%); average {tot.mean():.2f} sets a day (chance 9.6).')
