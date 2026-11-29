"""SUPREME-40 gap study, step 4: current model (B) vs B + 17 new operation features (E) on ALL 24 sets, 4 folds of
6 sets (each set scored by a model that never saw it), paired.  Per fold + total, sets/day of 24, days 12+/15+/18+.
Usage: python3 tools/sup40_gap_allfolds.py <f4deep.pkl> <sup.npz> <extra.npz> <oofE.npy out>"""
import sys, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); X, y, K = Z['X'], Z['y'], Z['k']; E = np.load(sys.argv[3])['E']
n = len(D); rk = np.array([d['k'] for d in D]); res = np.array([d['res'] for d in D]); XE = np.hstack([X, E])
H = {'B': np.zeros(n, bool), 'E': np.zeros(n, bool)}; PE = np.zeros((n, 100), np.float32)
print('| fold (test sets) | B current | E + new ops | only E | only B | z |\n|---|---|---|---|---|---|')
for q in range(4):
    te = list(range(6 * q + 1, 6 * q + 7)); tr = ~np.isin(K, te); ri = np.isin(rk, te)
    for nm, M in (('B', X), ('E', XE)):
        m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000,
                                           l2_regularization=1.0, early_stopping=True, validation_fraction=0.15, random_state=0).fit(M[tr], y[tr])
        p = m.predict_proba(M[np.isin(K, te)])[:, 1].reshape(-1, 100)
        if nm == 'E': PE[ri] = p
        H[nm][ri] = (np.argsort(-p, axis=1, kind='stable')[:, :40] == res[ri, None]).any(1)
    a, b = int((H['E'][ri] & ~H['B'][ri]).sum()), int((H['B'][ri] & ~H['E'][ri]).sum())
    print(f'| {q+1} ({te[0]}-{te[-1]}) | {100*H["B"][ri].mean():.2f}% | {100*H["E"][ri].mean():.2f}% | {a} | {b} | {(a-b)/np.sqrt(a+b):+.2f} |', flush=True)
a, b = int((H['E'] & ~H['B']).sum()), int((H['B'] & ~H['E']).sum())
print(f'| **all 24** | **{100*H["B"].mean():.2f}%** | **{100*H["E"].mean():.2f}%** | {a} | {b} | **{(a-b)/np.sqrt(a+b):+.2f}** |\n')
np.save(sys.argv[4], PE)
by = {k: np.where(rk == k)[0] for k in range(1, 25)}; ND = min(len(v) for v in by.values())
print(f'| per day across 24 sets ({ND} days) | avg | last 10 | last 100 | best | days 12+ | days 15+ | days 18+ |\n|---|---|---|---|---|---|---|---|')
for nm in ('B', 'E'):
    d = np.array([sum(int(H[nm][by[k][-j]]) for k in by) for j in range(1, ND + 1)])
    print(f'| {nm} | {d.mean():.2f} | {d[:10].mean():.2f} | {d[:100].mean():.2f} | {d.max()} | {(d>=12).sum()} | {(d>=15).sum()} | {(d>=18).sum()} |')
