"""Train the DEEP 🏆 SUPREME-40 team on all 24 sets (user 2026-12-13 'implement supreme40 more deep').
Same team recipe as tools/supreme40_train.py (A slow-learner + C bag-3) on 63 features = 23 SUPREME + 17 efeats + 14 efeats2 + 9 efeats3.
Fair 4-fold test (tools/sup40_deep_test.py, spl/sup40_deep_test.md): 44.72% -> 45.34% (z +3.16), last year 45.69 -> 46.15%, 18 of 24 sets gain.
Saves tools/supreme40_model.pkl with 'deep': True (supreme10.top40 then adds efeats2 + efeats3).  Old model: ~/.cache/datascinceanal/supreme40_model.before_deep.pkl
Usage: python3 tools/supreme40_train_deep.py"""
import os, sys, pickle, numpy as np
sys.path.insert(0, 'tools')
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from supreme10 import efeats2, efeats3
from openclose_study import seq_of, rank_all_of
from slot4_study import load
C = os.path.expanduser('~/.cache/datascinceanal')
Z = np.load(f'{C}/sup.npz'); X, y = Z['X'], Z['y']; E = np.load(f'{C}/extra.npz')['E']
XT = np.load(f'{C}/bigdata_test_X.npy'); E23 = XT[:, :, 17:].reshape(-1, 23)
R = load('set01'); rank_all_of(1, R); S = seq_of(1); i = 0                     # live feature code == training features
for r in R:
    h = [v for v in S[:r['pos']] if v is not None]
    if len(h) < 50 or not r.get('rank_all'): continue
    if i in (0, 500, 1000):
        raw = list(S[:r['pos']])
        while raw and raw[-1] is None: raw.pop()
        assert np.allclose(np.hstack([efeats2(raw, len(raw)), efeats3(raw, len(raw))]), E23[100 * i:100 * i + 100]), i
    i += 1
print('live deep features = training features: ok', flush=True)
XE = np.hstack([X, E, E23]).astype(np.float32); base = dict(l2_regularization=1.0, early_stopping=True, validation_fraction=0.15)
A = HGB(max_iter=1500, learning_rate=0.02, max_leaf_nodes=31, min_samples_leaf=2000, random_state=0, **base).fit(XE, y); print('A trees', A.n_iter_, flush=True)
Cs = [HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=ml, min_samples_leaf=msl, random_state=s, **base).fit(XE, y)
      for s, ml, msl in ((1, 31, 2000), (2, 15, 4000), (3, 47, 1000))]
sub = np.random.default_rng(0).choice(len(y), 500000, replace=False)
ma = A.predict_proba(XE[sub])[:, 1].mean(); mc = np.mean([m.predict_proba(XE[sub])[:, 1] for m in Cs], 0).mean()
pickle.dump({'A': A, 'C': Cs, 'ma': float(ma), 'mc': float(mc), 'deep': True}, open(f'{C}/supreme40_model_deep.pkl', 'wb'))
print('saved', f'{C}/supreme40_model_deep.pkl', ma, mc, flush=True)
