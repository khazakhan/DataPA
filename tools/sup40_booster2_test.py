"""SUPREME-40 booster study 2: learn / prove.  Base = current SUPREME-40 features (23 + 17).  Adds groups of
supreme10.efeats2: identity (number / tens / units), digit Markov (1 and 2 back), op context, weekday column.
LEARN: Sets 1-12 2-fold.  PROVE: train 1-12 -> 13-24 and 4 folds of all 24 (each set unseen), paired vs base.
Usage: python3 tools/sup40_booster2_test.py <f4deep.pkl> <sup.npz> <extra.npz> <extra2.npz>"""
import sys, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); K, y = Z['k'], Z['y']
XB = np.hstack([Z['X'], np.load(sys.argv[3])['E']]); E2 = np.load(sys.argv[4])['E']
n = len(D); rk = np.array([d['k'] for d in D]); res = np.array([d['res'] for d in D])
G = {'identity': [0, 1, 2], 'digit Markov': [4, 5, 6, 7, 8, 9], 'op context': [10, 11], 'weekday column': [3, 12, 13]}
V = {'base (SUPREME-40 now)': []}; V.update({'+ ' + g: c for g, c in G.items()}); V['+ all four'] = sum(G.values(), [])
def hits(cols, tr_s, te_s):
    M = np.hstack([XB, E2[:, cols]]) if cols else XB; tr = np.isin(K, tr_s)
    m = HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000, l2_regularization=1.0,
            early_stopping=True, validation_fraction=0.15, random_state=0).fit(M[tr], y[tr])
    ri = np.where(np.isin(rk, te_s))[0]; p = m.predict_proba(M[np.isin(K, te_s)])[:, 1].reshape(-1, 100)
    return ri, (np.argsort(-p, axis=1, kind='stable')[:, :40] == res[ri, None]).any(1)
A, B, C = list(range(1, 7)), list(range(7, 13)), list(range(13, 25))
print('### LEARN (Sets 1-12, 2-fold)\n\n| variant | learn | vs base |\n|---|---|---|')
L = {}
for nm, c in V.items():
    L[nm] = np.concatenate([hits(c, A, B)[1], hits(c, B, A)[1]])
    print(f'| {nm} | {100*L[nm].mean():.2f}% | {100*(L[nm].mean()-L["base (SUPREME-40 now)"].mean()):+.2f} |', flush=True)
best = max((k for k in L if not k.startswith('base')), key=lambda k: L[k].mean())
print(f'\nLEARN best: **{best}**\n\n### PROVE\n\n| variant | train 1-12 -> 13-24 | z | 4 folds all 24 | z |\n|---|---|---|---|---|')
_, hb = hits([], list(range(1, 13)), C)
def four(c):
    h = np.zeros(n, bool)
    for q in range(4):
        te = list(range(6 * q + 1, 6 * q + 7)); ri, hh = hits(c, [s for s in range(1, 25) if s not in te], te); h[ri] = hh
    return h
hb4 = four([]); print(f'| base | {100*hb.mean():.2f}% | | {100*hb4.mean():.2f}% | |', flush=True)
zz = lambda a, b: (int((a & ~b).sum()) - int((b & ~a).sum())) / np.sqrt(max(1, int((a ^ b).sum())))
for nm in dict.fromkeys([best, '+ all four']):
    _, h = hits(V[nm], list(range(1, 13)), C); h4 = four(V[nm])
    print(f'| {nm} | {100*h.mean():.2f}% | {zz(h, hb):+.2f} | {100*h4.mean():.2f}% | {zz(h4, hb4):+.2f} |', flush=True)
print('\nRule: implement only if the LEARN best also wins PROVE (z >= +2 on 13-24 or on 4 folds with 13-24 up).')
