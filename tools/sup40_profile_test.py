"""SUPREME-40 + chart profile (supreme10.efeats3).  Build features (cached), then LEARN Sets 1-12 2-fold,
PROVE train 1-12 -> 13-24 and 4 folds of all 24, single model, paired vs current SUPREME-40 features.
Usage: python3 tools/sup40_profile_test.py <f4deep.pkl> <sup.npz> <extra.npz> <profile.npz>"""
import sys, os, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
sys.path.insert(0, 'tools')
from supreme10 import efeats3
from openclose_study import seq_of, rank_all_of
from slot4_study import load
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); K, y = Z['k'], Z['y']
XB = np.hstack([Z['X'], np.load(sys.argv[3])['E']]); n = len(D); rk = np.array([d['k'] for d in D]); res = np.array([d['res'] for d in D])
if os.path.exists(sys.argv[4]): F = np.load(sys.argv[4])['F']
else:
    F = []; i = 0
    for k in range(1, 25):
        R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
        for r in R:
            if len([v for v in S[:r['pos']] if v is not None]) < 50 or not r.get('rank_all'): continue
            assert D[i]['res'] == r['result']; i += 1; F.append(efeats3(S, r['pos']))
    F = np.vstack(F); np.savez_compressed(sys.argv[4], F=F)
def hits(add, tr_s, te_s):
    M = np.hstack([XB, F]) if add else XB; tr = np.isin(K, tr_s)
    m = HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000, l2_regularization=1.0,
            early_stopping=True, validation_fraction=0.15, random_state=0).fit(M[tr], y[tr])
    ri = np.where(np.isin(rk, te_s))[0]; p = m.predict_proba(M[np.isin(K, te_s)])[:, 1].reshape(-1, 100)
    return ri, (np.argsort(-p, axis=1, kind='stable')[:, :40] == res[ri, None]).any(1)
z = lambda a, b: (int((a & ~b).sum()) - int((b & ~a).sum())) / np.sqrt(max(1, int((a ^ b).sum())))
A, B, C = list(range(1, 7)), list(range(7, 13)), list(range(13, 25))
l0 = np.concatenate([hits(0, A, B)[1], hits(0, B, A)[1]]); l1 = np.concatenate([hits(1, A, B)[1], hits(1, B, A)[1]])
print(f'| | SUPREME-40 features now | + chart profile |\n|---|---|---|\n| LEARN Sets 1-12 (2-fold) | {100*l0.mean():.2f}% | {100*l1.mean():.2f}% ({100*(l1.mean()-l0.mean()):+.2f}) |', flush=True)
_, p0 = hits(0, list(range(1, 13)), C); _, p1 = hits(1, list(range(1, 13)), C)
print(f'| PROVE train 1-12 -> 13-24 | {100*p0.mean():.2f}% | {100*p1.mean():.2f}% (z {z(p1, p0):+.2f}) |', flush=True)
f0 = np.zeros(n, bool); f1 = np.zeros(n, bool)
for q in range(4):
    te = list(range(6 * q + 1, 6 * q + 7)); trs = [s for s in range(1, 25) if s not in te]
    ri, a = hits(0, trs, te); f0[ri] = a; ri, b = hits(1, trs, te); f1[ri] = b
print(f'| 4 folds, all 24 | {100*f0.mean():.2f}% | {100*f1.mean():.2f}% (z {z(f1, f0):+.2f}) |')
print(f'| 4 folds, Sets 13-24 | {100*f0[rk>12].mean():.2f}% | {100*f1[rk>12].mean():.2f}% (z {z(f1[rk>12], f0[rk>12]):+.2f}) |')
print('\nRule: implement only if LEARN is up and PROVE (13-24) z >= +2.')
