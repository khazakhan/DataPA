"""Team SUPREME-40 (slow-learn A + bag-3 C) with vs without number identity (number / tens / units, efeats2 cols 0-2),
4 folds of 6 sets (every set unseen), paired against the saved team scores.  Per day of 24 + last 10 / 7 days.
Usage: python3 tools/sup40_team_identity.py <f4deep.pkl> <sup.npz> <extra.npz> <extra2.npz> <oofAC.npy> <out.npy>"""
import sys, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); K, y = Z['k'], Z['y']
X = np.hstack([Z['X'], np.load(sys.argv[3])['E'], np.load(sys.argv[4])['E'][:, :3]])
n = len(D); rk = np.array([d['k'] for d in D]); res = np.array([d['res'] for d in D])
base = dict(l2_regularization=1.0, early_stopping=True, validation_fraction=0.15)
PA = np.zeros((n, 100), np.float32); PC = np.zeros((n, 100), np.float32)
for q in range(4):
    te = list(range(6 * q + 1, 6 * q + 7)); tr = ~np.isin(K, te); ri = np.isin(rk, te); Xt = X[np.isin(K, te)]
    PA[ri] = HGB(max_iter=1500, learning_rate=0.02, max_leaf_nodes=31, min_samples_leaf=2000, random_state=0, **base).fit(X[tr], y[tr]).predict_proba(Xt)[:, 1].reshape(-1, 100)
    PC[ri] = np.mean([HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=ml, min_samples_leaf=msl, random_state=s, **base).fit(X[tr], y[tr]).predict_proba(Xt)[:, 1]
                      for s, ml, msl in ((1, 31, 2000), (2, 15, 4000), (3, 47, 1000))], 0).reshape(-1, 100)
    print('fold', q, file=sys.stderr, flush=True)
P = PA / PA.mean() + PC / PC.mean(); np.save(sys.argv[6], P)
top = lambda Q: (np.argsort(-Q, axis=1, kind='stable')[:, :40] == res[:, None]).any(1)
h0, h1 = top(np.load(sys.argv[5])), top(P)
by = {k: np.where(rk == k)[0] for k in range(1, 25)}; ND = min(len(v) for v in by.values())
print('| | team now | team + identity |\n|---|---|---|')
for nm, m in (('Sets 1-12', rk <= 12), ('Sets 13-24', rk > 12), ('all 24', rk > 0)):
    print(f'| {nm} | {100*h0[m].mean():.2f}% | {100*h1[m].mean():.2f}% |')
a, b = int((h1 & ~h0).sum()), int((h0 & ~h1).sum()); a2, b2 = int((h1 & ~h0)[rk > 12].sum()), int((h0 & ~h1)[rk > 12].sum())
print(f'| paired z (all 24 / Sets 13-24) | | {(a-b)/np.sqrt(a+b):+.2f} / {(a2-b2)/np.sqrt(a2+b2):+.2f} |')
for nm, h in (('team now', h0), ('team + identity', h1)):
    d = np.array([sum(int(h[by[k][-j]]) for k in by) for j in range(1, ND + 1)])
    print(f'\n{nm}: sets/day {d.mean():.2f}, 12+ {(d>=12).sum()}, 15+ {(d>=15).sum()}, 18+ {(d>=18).sum()}, best {d.max()}; '
          f'last 10 days {list(map(int, d[:10]))} = {d[:10].sum()}/240; last 7 = {d[:7].sum()}/168')
