"""FFF 20 vs FFF 30 (OPEN5xCLOSE6, OPEN6xCLOSE5) on the 24 sets: last day + learn/prove (user 2026-11-29)."""
import sys
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
shapes = {'FFF 20 (OPEN4xCLOSE5)': (4, 5), 'FFF 30 = OPEN5xCLOSE6': (5, 6), 'FFF 30 = OPEN6xCLOSE5': (6, 5)}
allh = {s: [0, 0, 0, 0] for s in shapes}; last = {s: [] for s in shapes}
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    R = [x for x in R if x.get('rank_all')]
    for i, r in enumerate(R):
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50: continue
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        o, c = g['_oc2']['open'], g['_oc2']['close']; t, u = divmod(r['result'], 10)
        for s, (a_, b_) in shapes.items():
            hit = t in o[:a_] and u in c[:b_]
            j = 0 if k <= 12 else 2; allh[s][j] += hit; allh[s][j + 1] += 1
            if i == len(R) - 1: last[s].append((k, r['result'], hit))
for s in shapes:
    L = allh[s]
    print(f"{s}: last day {sum(x for _,_,x in last[s])} of 24 ({', '.join(f'Set {k:02d}: {v:02d}' for k,v,x in last[s] if x)}); learn {100*L[0]/L[1]:.2f}% prove {100*L[2]/L[3]:.2f}%")
