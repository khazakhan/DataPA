"""Train the 🏆 SUPREME-40 models on all 24 sets and save tools/supreme40_model.pkl.
2026-11-30 (tools/sup40_angles.py): SUPREME-40 = average of A (slow-learn: lr 0.02, up to 1500 trees) and
C (bag-3: 3 seeds / tree sizes), each score divided by its mean - learn +0.19, prove 13-24 44.77% vs 44.31%
(z +2.31).  Features = 23 SUPREME + 17 new op features (supreme10.efeats); first checks the live feature code
rebuilds the study features.  Usage: python3 tools/supreme40_train.py <sup.npz> <extra.npz>"""
import sys, pickle, numpy as np
sys.path.insert(0, 'tools')
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from supreme10 import efeats
from slot4_study import load
from openclose_study import rank_all_of, seq_of
Z = np.load(sys.argv[1]); X, y = Z['X'], Z['y']; E = np.load(sys.argv[2])['E']
R = load('set01'); rank_all_of(1, R); S = seq_of(1); i = 0
for r in R:
    h = [v for v in S[:r['pos']] if v is not None]
    if len(h) < 50 or not r.get('rank_all'): continue
    if i in (0, 500, 1000): assert np.allclose(efeats(S, r['pos']), E[100 * i:100 * i + 100]), i
    i += 1
print('live features = study features: ok', flush=True)
XE = np.hstack([X, E]); base = dict(l2_regularization=1.0, early_stopping=True, validation_fraction=0.15)
A = HGB(max_iter=1500, learning_rate=0.02, max_leaf_nodes=31, min_samples_leaf=2000, random_state=0, **base).fit(XE, y)
print('A trees', A.n_iter_, flush=True)
C = [HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=ml, min_samples_leaf=msl, random_state=s, **base).fit(XE, y)
     for s, ml, msl in ((1, 31, 2000), (2, 15, 4000), (3, 47, 1000))]
sub = np.random.default_rng(0).choice(len(y), 500000, replace=False)
ma = A.predict_proba(XE[sub])[:, 1].mean(); mc = np.mean([m.predict_proba(XE[sub])[:, 1] for m in C], 0).mean()
pickle.dump({'A': A, 'C': C, 'ma': float(ma), 'mc': float(mc)}, open('tools/supreme40_model.pkl', 'wb'))
print('saved tools/supreme40_model.pkl', ma, mc)
