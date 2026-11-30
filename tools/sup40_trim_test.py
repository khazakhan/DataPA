"""SUPREME-40 trim test (from the X-ray: shuffling EP / ROOT followers (+0.36) and op frequency (+0.11) RAISED the rate).
Variants: drop followers (cols 11, 12); drop followers + op frequency (23-27).  Single model; LEARN Sets 1-12 2-fold;
PROVE train 1-12 -> 13-24 and 4 folds.  Usage: python3 tools/sup40_trim_test.py <f4deep.pkl> <sup.npz> <extra.npz>"""
import sys, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); K, y = Z['k'], Z['y']
X = np.hstack([Z['X'], np.load(sys.argv[3])['E']]); n = len(D); rk = np.array([d['k'] for d in D]); res = np.array([d['res'] for d in D])
V = {'now (40 features)': [], 'drop followers': [11, 12], 'drop followers + op frequency': [11, 12, 23, 24, 25, 26, 27]}
def hits(drop, tr_s, te_s):
    keep = [c for c in range(X.shape[1]) if c not in drop]; tr = np.isin(K, tr_s)
    m = HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000, l2_regularization=1.0,
            early_stopping=True, validation_fraction=0.15, random_state=0).fit(X[tr][:, keep], y[tr])
    ri = np.where(np.isin(rk, te_s))[0]; p = m.predict_proba(X[np.isin(K, te_s)][:, keep])[:, 1].reshape(-1, 100)
    return ri, (np.argsort(-p, axis=1, kind='stable')[:, :40] == res[ri, None]).any(1)
z = lambda a, b: (int((a & ~b).sum()) - int((b & ~a).sum())) / np.sqrt(max(1, int((a ^ b).sum())))
A, B, C = list(range(1, 7)), list(range(7, 13)), list(range(13, 25))
L = {k: np.concatenate([hits(v, A, B)[1], hits(v, B, A)[1]]) for k, v in V.items()}
Pp = {k: hits(v, list(range(1, 13)), C)[1] for k, v in V.items()}
F = {}
for k, v in V.items():
    f = np.zeros(n, bool)
    for q in range(4):
        te = list(range(6 * q + 1, 6 * q + 7)); ri, h = hits(v, [s for s in range(1, 25) if s not in te], te); f[ri] = h
    F[k] = f
b = 'now (40 features)'
print('| variant | LEARN 1-12 | PROVE 13-24 (z) | 4 folds all 24 (z) | 4 folds 13-24 |\n|---|---|---|---|---|')
for k in V:
    print(f'| {k} | {100*L[k].mean():.2f}% | {100*Pp[k].mean():.2f}% ({z(Pp[k], Pp[b]):+.2f}) | {100*F[k].mean():.2f}% ({z(F[k], F[b]):+.2f}) | {100*F[k][rk>12].mean():.2f}% |')
print('\nRule: implement only if LEARN is up and PROVE z >= +2.')
