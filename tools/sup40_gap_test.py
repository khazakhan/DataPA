"""SUPREME-40 gap study, step 3: learn / prove (user 2026-11-29 deep dive).  Variants of the SUPREME model:
  B  = current SUPREME (23 features)            E  = B + 17 new operation features (tools/sup40_extra_build.py)
  G* = B + one group of the new features         H  = B with bigger trees (63 leaves, min leaf 500)
LEARN (choose): sets 1-12 only, 2-fold (train 1-6 -> test 7-12, train 7-12 -> test 1-6).
PROVE (judge):  train on 1-12 -> test 13-24, paired against B; a variant is implemented only if it wins here.
Usage: python3 tools/sup40_gap_test.py <f4deep.pkl> <sup.npz> <extra.npz>"""
import sys, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); X, y, K = Z['X'], Z['y'], Z['k']; E = np.load(sys.argv[3])['E']
n = len(D); rk = np.array([d['k'] for d in D]); res = np.array([d['res'] for d in D])
GROUPS = {'op freq EP': [0, 1, 2, 3, 4], 'lag-2 ops': [5, 6], 'column (7 back)': [7, 8, 9, 10], 'tens/units gap+count': [11, 12, 13, 14],
          'family': [15, 16]}
def model(big=False):
    return HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=63 if big else 31,
        min_samples_leaf=500 if big else 2000, l2_regularization=1.0, early_stopping=True, validation_fraction=0.15, random_state=0)
def hits(cols, tr_sets, te_sets, big=False):
    M = np.hstack([X, E[:, cols]]) if cols else X
    tr = np.isin(K, tr_sets); m = model(big).fit(M[tr], y[tr])
    ri = np.where(np.isin(rk, te_sets))[0]; p = m.predict_proba(M[np.isin(K, te_sets)])[:, 1].reshape(-1, 100)
    return ri, (np.argsort(-p, axis=1, kind='stable')[:, :40] == res[ri, None]).any(1)
allE = list(range(E.shape[1]))
V = {'B current': ([], False), 'E all new ops': (allE, False), 'H bigger trees': ([], True), 'EH new ops + bigger': (allE, True)}
V.update({f'G {g}': (c, False) for g, c in GROUPS.items()})
A, Bs, C = list(range(1, 7)), list(range(7, 13)), list(range(13, 25))
print('### LEARN (Sets 1-12, 2-fold): top-40 rate\n\n| variant | train 1-6 -> 7-12 | train 7-12 -> 1-6 | learn total | vs B |\n|---|---|---|---|---|')
L = {}
for nm, (c, big) in V.items():
    _, h1 = hits(c, A, Bs, big); _, h2 = hits(c, Bs, A, big); L[nm] = np.concatenate([h1, h2])
    print(f'| {nm} | {100*h1.mean():.2f}% | {100*h2.mean():.2f}% | {100*L[nm].mean():.2f}% | {100*(L[nm].mean()-L["B current"].mean()):+.2f} |', flush=True)
best = max((k for k in L if k != 'B current'), key=lambda k: L[k].mean())
print(f'\nBest on LEARN: **{best}**\n\n### PROVE (train Sets 1-12 -> test Sets 13-24, never seen)\n\n| variant | rate | sets/day of 12 | only this | only B | z |\n|---|---|---|---|---|---|')
ri, hb = hits(V['B current'][0], list(range(1, 13)), C, V['B current'][1])
by = {k: np.where(rk[ri] == k)[0] for k in C}; ND = min(len(v) for v in by.values())
day = lambda h: np.array([sum(int(h[by[k][-b]]) for k in C) for b in range(1, ND + 1)]).mean()
print(f'| B current | {100*hb.mean():.2f}% | {day(hb):.2f} | | | |')
for nm in dict.fromkeys([best, 'E all new ops', 'EH new ops + bigger', 'H bigger trees']):
    _, h = hits(V[nm][0], list(range(1, 13)), C, V[nm][1]); a, b = int((h & ~hb).sum()), int((hb & ~h).sum())
    print(f'| {nm}{" (learn best)" if nm == best else ""} | {100*h.mean():.2f}% | {day(h):.2f} | {a} | {b} | {(a-b)/np.sqrt(a+b):+.2f} |', flush=True)
print('\nRule: implement only if the LEARN-best variant also beats B on PROVE with z >= +2.')
