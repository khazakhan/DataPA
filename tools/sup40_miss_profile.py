"""SUPREME-40 miss deep dive, step 1 (user 2026-11-29 'find the gaps in supreme-40 which are missing the results
... find the cause and operations').  Out-of-fold scores (4 folds of 6 sets, each set never seen).  For the
missed rounds: where the result ranked (41-100), and which features the missed results carry compared with the
other numbers ranked 41-100 in the same rounds (lift > 1 = the miss is over-represented there = a fixable gap).
Usage: python3 tools/sup40_miss_profile.py <f4deep.pkl> <sup.npz> <oof.npy out>"""
import sys, os, pickle, numpy as np
sys.path.insert(0, 'tools'); from supreme10 import NAMES
from sklearn.ensemble import HistGradientBoostingClassifier
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); X, y, K = Z['X'], Z['y'], Z['k']
n = len(D); rk = np.array([d['k'] for d in D])
if os.path.exists(sys.argv[3]): P = np.load(sys.argv[3])
else:
    P = np.zeros((n, 100), np.float32)
    for q in range(4):
        te = list(range(6 * q + 1, 6 * q + 7)); tr = ~np.isin(K, te)
        m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000,
                                           l2_regularization=1.0, early_stopping=True, validation_fraction=0.15, random_state=0).fit(X[tr], y[tr])
        P[np.isin(rk, te)] = m.predict_proba(X[np.isin(K, te)])[:, 1].reshape(-1, 100)
    np.save(sys.argv[3], P)
res = np.array([d['res'] for d in D]); R = np.argsort(np.argsort(-P, axis=1, kind='stable'), axis=1)  # rank 0..99
rr = R[np.arange(n), res]; miss = rr >= 40
print(f'Rounds {n}; SUPREME-40 hits {100*(~miss).mean():.2f}%, misses {miss.sum()}\n')
print('### Where the missed results ranked\n\n| rank band | share of all results | (chance) |\n|---|---|---|')
for a, b in ((0, 40), (40, 50), (50, 60), (60, 70), (70, 80), (80, 90), (90, 100)):
    print(f'| {a+1}-{b} | {100*((rr>=a)&(rr<b)).mean():.2f}% | {b-a}% |')
X3 = X.reshape(n, 100, -1)
print('\n### Missed results vs other numbers ranked 41-100 (same rounds)\n\n| feature | value | share of missed results | share of other 41-100 numbers | lift |\n|---|---|---|---|---|')
mi = np.where(miss)[0]; F = X3[mi]; rows_res = F[np.arange(len(mi)), res[mi]]
mask = R[mi] >= 40; mask[np.arange(len(mi)), res[mi]] = False
bins = {'gap': [(0, 0), (1, 3), (4, 10), (11, 30), (31, 100), (101, 9999)], 'count 30': [(0, 0), (1, 1), (2, 9)],
        'count 100': [(0, 0), (1, 1), (2, 2), (3, 99)], 'OPEN place': [(0, 1), (2, 4), (5, 7), (8, 9)],
        'CLOSE place': [(0, 1), (2, 4), (5, 7), (8, 9)], 'vote place': [(0, 19), (20, 39), (40, 40)],
        'tens op EP': [(j, j) for j in range(10)], 'units op EP': [(j, j) for j in range(10)],
        'tens op ROOT': [(j, j) for j in range(10)], 'units op ROOT': [(j, j) for j in range(10)],
        'EP follower': [(0, 0), (1, 99)], 'ROOT follower': [(0, 0), (1, 99)], 'is EP': [(1, 1)], 'is ROOT': [(1, 1)],
        'EP reverse': [(1, 1)], 'EP full cut': [(1, 1)], 'double': [(1, 1)]}
out = []
for nm, bb in bins.items():
    j = NAMES.index(nm); a, o = rows_res[:, j], F[:, :, j][mask]
    for lo, hi in bb:
        s1, s2 = ((a >= lo) & (a <= hi)).mean(), ((o >= lo) & (o <= hi)).mean()
        out.append((nm, f'{lo}' if lo == hi else f'{lo}-{hi}', s1, s2, s1 / s2 if s2 else 0))
for nm, v, s1, s2, l in out:
    print(f'| {nm} | {v} | {100*s1:.2f}% | {100*s2:.2f}% | {"**" if abs(l-1)>0.08 else ""}{l:.2f}{"**" if abs(l-1)>0.08 else ""} |')
