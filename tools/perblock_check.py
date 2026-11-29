import sys
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
B = {i: [0, 0, 0, 0] for i in range(1, 5)}   # n, fff, f4, v40
for k in range(1, 25):
    ncol = len(open(f'holdout_sets/set{k:02d}.txt').readline().split())
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    R = [x for x in R if x.get('rank_all')]
    rows = sorted({r['pos'] // ncol for r in R})[-4:][::-1]   # rows[0] = last block
    for r in R:
        rw = r['pos'] // ncol
        if rw not in rows: continue
        i = rows.index(rw) + 1
        h = [v for v in S[:r['pos']] if v is not None]
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        o, c = g['_oc2']['open'], g['_oc2']['close']; v = r['result']; ra = r['rank_all']; ep = h[-1]
        f4 = ra[:3] + [ep if r['rate'] >= 0.01 and ep not in ra[:3] else ra[3]]
        B[i][0] += 1; B[i][1] += v // 10 in o[:6] and v % 10 in c[:5]; B[i][2] += v in f4; B[i][3] += v in ra[:40]
print('| Block (1 = last) | Results (24 sets) | FFF 30 | NEW FINAL 4 | VOTE 40 |\n|---|---|---|---|---|')
for i in range(1, 5):
    n, f, f4, v = B[i]
    print(f'| {i} | {n} | **{f}** ({100*f/n:.0f}%, chance {0.3*n:.0f}) | **{f4}** (chance {0.04*n:.1f}) | **{v}** ({100*v/n:.0f}%, chance {0.4*n:.0f}) |')
