"""SUPREME-40 op-queue features (user 2026-12-08: 'pick the suitable previous operations' - queue after the same LAST 2 / 3
operations; SUPREME-40 already has the 1-operation queue).  Same rounds / order as supreme10_build.py / sup40_extra2_build.py.
Per candidate v (rows 0-99): share of votes for op(EP->v) after the same last 2 ops, after the same last 3 ops, and log
match counts.  Usage: python3 tools/sup40_opqueue_build.py <f4deep.pkl> <out.npz>"""
import sys, pickle, collections, numpy as np
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
D = pickle.load(open(sys.argv[1], 'rb')); E = []; i = 0
V = np.arange(100)
def opv(a, b): return ((b // 10 - a // 10) % 10) * 10 + ((b % 10 - a % 10) % 10)
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    h = [v for v in S if v is not None]; idx = np.cumsum([v is not None for v in S])   # non-blank count up to each pos
    tab = {2: collections.defaultdict(lambda: np.zeros(100)), 3: collections.defaultdict(lambda: np.zeros(100))}
    ops = []; done = 0                                                   # tables hold ops among h[:done]
    for r in R:
        hh = [v for v in S[:r['pos']] if v is not None]
        if len(hh) < 50 or not r.get('rank_all'): continue
        n = len(hh)
        while done < n:                                                  # learn h[done] (op from h[done-1])
            if done >= 1:
                o = opv(h[done - 1], h[done]); j = len(ops)
                for q in (2, 3):
                    if j >= q: tab[q][tuple(ops[j - q:j])][o] += 1
                ops.append(o)
            done += 1
        assert D[i]['k'] == k and D[i]['res'] == r['result']
        ep = hh[-1]; cand = ((V // 10 - ep // 10) % 10) * 10 + ((V % 10 - ep % 10) % 10)   # op that turns EP into v
        F = []
        for q in (2, 3):
            c = tab[q].get(tuple(ops[-q:])) if len(ops) >= q else None
            tot = c.sum() if c is not None else 0
            F.append(c[cand] / tot if tot else np.full(100, 0.01)); F.append(np.full(100, np.log1p(tot)))
        E.append(np.column_stack(F)); i += 1
    print('set', k, i, file=sys.stderr, flush=True)
assert i == len(D)
np.savez_compressed(sys.argv[2], E=np.vstack(E).astype(np.float32))
