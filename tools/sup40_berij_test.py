"""SUPREME-40 + berij / farak operations (user 2026-11-30: apply the result structure from the sources).
berij = (tens + units) % 10, farak = (tens - units) % 10 of a jodi.  Per number v: berij(v), farak(v), berij step
from EP, farak step from EP, how often that berij step / farak step happened in the chart's own history (all / 300).
LEARN Sets 1-12 2-fold; PROVE train 1-12 -> 13-24 and 4 folds, paired vs current SUPREME-40 features (single model).
Usage: python3 tools/sup40_berij_test.py <f4deep.pkl> <sup.npz> <extra.npz> <out_berij.npz>"""
import sys, os, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
sys.path.insert(0, 'tools')
from openclose_study import seq_of
from slot4_study import load
from openclose_study import rank_all_of
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); K, y = Z['k'], Z['y']
XB = np.hstack([Z['X'], np.load(sys.argv[3])['E']]); n = len(D); rk = np.array([d['k'] for d in D]); res = np.array([d['res'] for d in D])
V = np.arange(100); BV, FV = (V // 10 + V % 10) % 10, (V // 10 - V % 10) % 10
if os.path.exists(sys.argv[4]): F = np.load(sys.argv[4])['F']
else:
    F = []; i = 0
    for k in range(1, 25):
        R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
        for r in R:
            h = np.array([v for v in S[:r['pos']] if v is not None])
            if len(h) < 50 or not r.get('rank_all'): continue
            assert D[i]['res'] == r['result']; i += 1
            b, f = (h // 10 + h % 10) % 10, (h // 10 - h % 10) % 10
            db, df = (b[1:] - b[:-1]) % 10, (f[1:] - f[:-1]) % 10
            sb, sf = (BV - b[-1]) % 10, (FV - f[-1]) % 10
            F.append(np.column_stack([BV, FV, sb, sf, np.bincount(db, minlength=10)[sb] / len(db), np.bincount(db[-300:], minlength=10)[sb] / len(db[-300:]),
                                      np.bincount(df, minlength=10)[sf] / len(df), np.bincount(df[-300:], minlength=10)[sf] / len(df[-300:])]).astype(np.float32))
    F = np.vstack(F); np.savez_compressed(sys.argv[4], F=F)
def hits(add, tr_s, te_s):
    M = np.hstack([XB, F]) if add else XB; tr = np.isin(K, tr_s)
    m = HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000, l2_regularization=1.0,
            early_stopping=True, validation_fraction=0.15, random_state=0).fit(M[tr], y[tr])
    ri = np.where(np.isin(rk, te_s))[0]; p = m.predict_proba(M[np.isin(K, te_s)])[:, 1].reshape(-1, 100)
    return ri, (np.argsort(-p, axis=1, kind='stable')[:, :40] == res[ri, None]).any(1)
A, B, C = list(range(1, 7)), list(range(7, 13)), list(range(13, 25))
l0 = np.concatenate([hits(0, A, B)[1], hits(0, B, A)[1]]); l1 = np.concatenate([hits(1, A, B)[1], hits(1, B, A)[1]])
print(f'| | SUPREME-40 features now | + berij / farak |\n|---|---|---|\n| LEARN Sets 1-12 (2-fold) | {100*l0.mean():.2f}% | {100*l1.mean():.2f}% ({100*(l1.mean()-l0.mean()):+.2f}) |', flush=True)
z = lambda a, b: (int((a & ~b).sum()) - int((b & ~a).sum())) / np.sqrt(max(1, int((a ^ b).sum())))
_, p0 = hits(0, list(range(1, 13)), C); _, p1 = hits(1, list(range(1, 13)), C)
print(f'| PROVE train 1-12 -> 13-24 | {100*p0.mean():.2f}% | {100*p1.mean():.2f}% (z {z(p1, p0):+.2f}) |')
print('\nRule: implement only if LEARN is up and PROVE z >= +2.')
