"""SUPREME-40 booster study 2 feature build (supreme10.efeats2), same rounds / order as supreme10_build.py.
Usage: python3 tools/sup40_extra2_build.py <f4deep.pkl> <out.npz>"""
import sys, pickle, numpy as np
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
from supreme10 import efeats2
D = pickle.load(open(sys.argv[1], 'rb')); E = []; i = 0
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    for r in R:
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50 or not r.get('rank_all'): continue
        assert D[i]['k'] == k and D[i]['res'] == r['result']
        E.append(efeats2(S, r['pos'])); i += 1
    print('set', k, i, file=sys.stderr, flush=True)
assert i == len(D)
np.savez_compressed(sys.argv[2], E=np.vstack(E))
