"""Train the 🏆 SUPREME-40 model (23 SUPREME features + 17 new op features) on all 24 sets and save
tools/supreme40_model.pkl.  Checks first that the shared live code (supreme10.efeats) rebuilds the study features.
Usage: python3 tools/supreme40_train.py <sup.npz> <extra.npz>"""
import sys, pickle, numpy as np
sys.path.insert(0, 'tools')
from sklearn.ensemble import HistGradientBoostingClassifier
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
m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000,
                                   l2_regularization=1.0, early_stopping=True, validation_fraction=0.15, random_state=0).fit(np.hstack([X, E]), y)
pickle.dump(m, open('tools/supreme40_model.pkl', 'wb')); print('saved tools/supreme40_model.pkl, iterations', m.n_iter_)
