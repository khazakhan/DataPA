"""SUPREME 10 per day / last day / 7-block on all 24 sets, each set predicted by a model that never saw it
(4 quarter folds, same model as tools/supreme10_study.py).  Usage: supreme10_days.py <f4deep.pkl> <sup.npz> [--n 20]"""
import sys, pickle, numpy as np
sys.argv += [] ; sys.path.insert(0, 'tools')
from sklearn.ensemble import HistGradientBoostingClassifier
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); X, y, K = Z['X'], Z['y'], Z['k']
N = int(sys.argv[sys.argv.index('--n') + 1]) if '--n' in sys.argv else 10
rk = np.array([d['k'] for d in D]); hit = np.zeros(len(D), bool); top = np.zeros((len(D), N), int)
for q in range(4):
    te = list(range(6 * q + 1, 6 * q + 7)); tr = ~np.isin(K, te); tm = np.isin(K, te)
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000,
                                       l2_regularization=1.0, early_stopping=True, validation_fraction=0.15, random_state=0).fit(X[tr], y[tr])
    p = m.predict_proba(X[tm])[:, 1].reshape(-1, 100); t = np.argsort(-p, axis=1, kind="stable")[:, :N]
    ri = np.where(np.isin(rk, te))[0]; top[ri] = t; hit[ri] = [D[i]['res'] in t[j] for j, i in enumerate(ri)]
by = {k: np.where(rk == k)[0] for k in range(1, 25)}
print(f'| Set | SUPREME {N} (last day) | Last day | Last 2nd day | Last 3rd day |\n|---|---|---|---|---|')
tot = [0, 0, 0]
for k, ii in by.items():
    c = []
    for j in range(3):
        i = ii[-1 - j]; h = hit[i]; tot[j] += h; r = D[i]['res']
        c.append(f"**{r:02d}** ✅ #{list(top[i]).index(r)+1}" if h else f"{r:02d} ❌")
    print(f"| {k:02d} | {' '.join(f'{v:02d}' for v in top[ii[-1]])} | {c[0]} | {c[1]} | {c[2]} |")
print(f'| **Passes** | | **{tot[0]} of 24** | **{tot[1]} of 24** | **{tot[2]} of 24** |')
days = [sum(hit[ii[-b]] for ii in by.values()) for b in range(1, 101)]
blk = [sum(hit[ii[-7 * b:len(ii) - 7 * (b - 1)]].any() for ii in by.values()) for b in range(1, 21)]
print(f'\nLast 100 days: avg {np.mean(days):.2f} sets/day (chance {0.24*N:.1f}), max {max(days)}, days with 12+: {sum(d >= 12 for d in days)}')
print(f'Last 20 blocks of 7: avg {np.mean(blk):.1f} of 24 sets with 1+ pass (chance {24*(1-(1-N/100)**7):.1f}), blocks with 12+: {sum(b >= 12 for b in blk)} of 20, last block {blk[0]}')
print(f'Every round: {100*hit.mean():.2f}% (chance {N}%)')
