"""SUPREME-40 'more data' booster test (2026-11-30).  New sets (27, 28, 29) -> SUPREME-40 features from their page
inputs (tools/newset_dump.py) with the same code as the live page (supreme10.feats + efeats).
PROVE: single model trained on Sets 1-12 vs Sets 1-12 + new sets, both tested on unseen Sets 13-24 (paired).
Also 4 folds of the 24 with / without the new sets added to every training fold.
Usage: python3 tools/sup40_moredata.py <f4deep.pkl> <sup.npz> <extra.npz> <out_new.npz> 27 28 29"""
import sys, os, json, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
sys.path.insert(0, 'tools')
from supreme10 import feats, efeats
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); K, y = Z['k'], Z['y']
X = np.hstack([Z['X'], np.load(sys.argv[3])['E']]); n = len(D); rk = np.array([d['k'] for d in D]); res = np.array([d['res'] for d in D])
NEW = [int(s) for s in sys.argv[5:]]
if os.path.exists(sys.argv[4]):
    z = np.load(sys.argv[4]); XN, yN, KN = z['X'], z['y'], z['k']
else:
    XN, yN, KN = [], [], []
    for k in NEW:
        S = [int(t) if t.isdigit() else None for t in open(f'holdout_sets/set{k:02d}.txt').read().split()]
        for l in open(f'holdout_sets/set{k:02d}_inputs.jsonl'):
            r = json.loads(l)
            if not r['pool'] or not r['o'] or not r['c'] or len(r['pool']) < 40: continue
            h = [v for v in S[:r['pos']] if v is not None]
            XN.append(np.hstack([feats(h, r['pool'], r['o'], r['c'], r['rate']), efeats(S, r['pos'])]))
            t = np.zeros(100, int); t[r['result']] = 1; yN.append(t); KN.append(np.full(100, k))
    XN, yN, KN = np.vstack(XN), np.concatenate(yN), np.concatenate(KN); np.savez_compressed(sys.argv[4], X=XN, y=yN, k=KN)
print(f'new rounds: ' + ', '.join(f'Set {k}: {int((KN == k).sum() / 100)}' for k in NEW) + '\n')
def fit_test(tr_mask, extra, te_s):
    Xt, yt = (np.vstack([X[tr_mask], XN]), np.concatenate([y[tr_mask], yN])) if extra else (X[tr_mask], y[tr_mask])
    m = HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000, l2_regularization=1.0,
            early_stopping=True, validation_fraction=0.15, random_state=0).fit(Xt, yt)
    ri = np.where(np.isin(rk, te_s))[0]; p = m.predict_proba(X[np.isin(K, te_s)])[:, 1].reshape(-1, 100)
    return ri, (np.argsort(-p, axis=1, kind='stable')[:, :40] == res[ri, None]).any(1)
z = lambda a, b: (int((a & ~b).sum()) - int((b & ~a).sum())) / np.sqrt(max(1, int((a ^ b).sum())))
C = list(range(13, 25)); tr = np.isin(K, range(1, 13))
_, a0 = fit_test(tr, False, C); _, a1 = fit_test(tr, True, C)
print(f'| test | without new sets | with new sets |\n|---|---|---|\n| PROVE: train 1-12 -> 13-24 | {100*a0.mean():.2f}% | {100*a1.mean():.2f}% (z {z(a1, a0):+.2f}) |', flush=True)
f0 = np.zeros(n, bool); f1 = np.zeros(n, bool)
for q in range(4):
    te = list(range(6 * q + 1, 6 * q + 7)); trm = ~np.isin(K, te)
    ri, h0 = fit_test(trm, False, te); f0[ri] = h0; ri, h1 = fit_test(trm, True, te); f1[ri] = h1
print(f'| 4 folds, all 24 | {100*f0.mean():.2f}% | {100*f1.mean():.2f}% (z {z(f1, f0):+.2f}) |')
print(f'| 4 folds, Sets 13-24 | {100*f0[rk>12].mean():.2f}% | {100*f1[rk>12].mean():.2f}% (z {z(f1[rk>12], f0[rk>12]):+.2f}) |')
print('\nRule: implement (retrain the live team with the new sets) only if PROVE is up with z >= +2, or every view is up.')
