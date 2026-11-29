"""SUPREME-40 gap study, step 2: NEW operation features the SUPREME model does not have (user 2026-11-29 deep
dive).  Same rounds / order as tools/supreme10_build.py.  Per number v (all 100), per round:
  op freq EP->v (both digits) in the chart's own history: all / last 300 / last 100 transitions
  tens-op freq / units-op freq EP->v, last 300           lag-2 op freq (number before EP -> v), last 300
  lag-2 follower count (h[-2] -> two later = v)          column: v count among the last 20 in the same column (7 back)
  column tens count / units count (last 20 same column)   column op freq (7-back -> v op code, last 300)
  tens gap, units gap, tens count 30, units count 30      family (cut / reverse family) count 30 / 100
Usage: python3 tools/sup40_extra_build.py <f4deep.pkl> <out.npz>"""
import sys, pickle, numpy as np
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
from supreme10 import efeats as feats, ENAMES   # shared with the live page
if __name__ == '__main__':
    D = pickle.load(open(sys.argv[1], 'rb')); E = []; i = 0
    for k in range(1, 25):
        R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
        for r in R:
            h = [v for v in S[:r['pos']] if v is not None]
            if len(h) < 50 or not r.get('rank_all'): continue
            d = D[i]; assert d['k'] == k and d['res'] == r['result']
            E.append(feats(S, r['pos'])); i += 1
        print('set', k, i, file=sys.stderr, flush=True)
    assert i == len(D)
    np.savez_compressed(sys.argv[2], E=np.vstack(E))
