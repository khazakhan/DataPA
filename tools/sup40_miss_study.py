"""DAY-24 SUPREME-40 miss study (user 2026-12-08: 'still more deep on 24 sets about misses, any gap fills needed fix that too').
Fair 4-fold scores (each block of 6 sets predicted by a model trained on the other 18), same model as sup40_booster2_test.py,
plus each round's history, so misses can be studied and gap-fill swaps tested.  Writes ~/.cache/datascinceanal/sup40_oof.pkl.
Usage: python3 tools/sup40_miss_study.py <f4deep.pkl> <sup.npz> <extra.npz>"""
import sys, pickle, os, numpy as np
sys.path.insert(0, 'tools')
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from slot4_study import load
from openclose_study import rank_all_of, seq_of
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); K, y = Z['k'], Z['y']
XB = np.hstack([Z['X'], np.load(sys.argv[3])['E']]); n = len(D); rk = np.array([d['k'] for d in D])
P = np.zeros((n, 100), np.float32)
for q in range(4):
    te = list(range(6 * q + 1, 6 * q + 7)); tr = ~np.isin(K, te)
    m = HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000, l2_regularization=1.0,
            early_stopping=True, validation_fraction=0.15, random_state=0).fit(XB[tr], y[tr])
    P[np.isin(rk, te)] = m.predict_proba(XB[np.isin(K, te)])[:, 1].reshape(-1, 100); print('fold', q, flush=True)
H = []; i = 0
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    for r in R:
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50 or not r.get('rank_all'): continue
        assert D[i]['k'] == k and D[i]['res'] == r['result']; H.append(np.array(h[-400:], np.int16)); i += 1
pickle.dump({'P': P, 'k': rk, 'res': np.array([d['res'] for d in D]), 'H': H}, open(os.path.expanduser('~/.cache/datascinceanal/sup40_oof.pkl'), 'wb'))
print('saved', n)
