"""SUPREME 10 feature build: every round of the 24 sets x all 100 numbers, via tools/supreme10.feats (the
same code the live page uses).  Usage: python3 tools/supreme10_build.py <f4deep.pkl> <out.npz>"""
import sys, pickle, numpy as np
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
from supreme10 import feats
D = pickle.load(open(sys.argv[1], 'rb'))
X = []; Y = []; K = []; RID = []; i = 0
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    for r in R:
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50 or not r.get('rank_all'): continue
        d = D[i]; assert d['k'] == k and d['res'] == r['result'] and d['pool'] == r['rank_all'][:40]
        X.append(feats(h, d['pool'], d['o'], d['c'], d['rate']))
        y = np.zeros(100, int); y[r['result']] = 1; Y.append(y); K.append(np.full(100, k)); RID.append(np.full(100, i)); i += 1
    print('set', k, i, file=sys.stderr, flush=True)
assert i == len(D)
np.savez_compressed(sys.argv[2], X=np.vstack(X), y=np.concatenate(Y), k=np.concatenate(K), rid=np.concatenate(RID))
