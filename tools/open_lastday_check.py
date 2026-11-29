"""FINAL 2 OPEN (2 tens) and OPEN #1 (first tens digit) on the 24 sets: last day, last 2nd/3rd day,
last 7 results per set, and every round (user 2026-11-29). Chance: OPEN 2 = 20%, OPEN #1 = 10%."""
import sys
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
FULL = '--full' in sys.argv
rows = {}; tot = [0, 0, 0]
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    R = [x for x in R if x.get('rank_all')]
    out = []
    for i, r in enumerate(R):
        if not FULL and i < len(R) - 7: continue
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50: continue
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        o = g['_oc2']['open']; t = r['result'] // 10
        out.append((r['result'], o[:2], t in o[:2], t == o[0]))
        tot[0] += 1; tot[1] += t in o[:2]; tot[2] += t == o[0]
    rows[k] = out
for d, name in ((1, 'LAST DAY'), (2, 'LAST 2nd DAY'), (3, 'LAST 3rd DAY')):
    print(f'\n### {name} (one result per set)\n\n| Set | Result | OPEN FINAL 2 | OPEN 2 pass | OPEN #1 pass |\n|---|---|---|---|---|')
    n2 = n1 = 0
    for k in range(1, 25):
        res, o2, p2, p1 = rows[k][-d]; n2 += p2; n1 += p1
        print(f"| {k:02d} | {res:02d} | {o2[0]} · {o2[1]} | {'✅' if p2 else '·'} | {'✅' if p1 else '·'} |")
    print(f'| **All 24** | | | **{n2} of 24** (chance 4.8) | **{n1} of 24** (chance 2.4) |')
n2 = sum(p2 for k in rows for _, _, p2, _ in rows[k][-7:]); n1 = sum(p1 for k in rows for *_, p1 in rows[k][-7:])
print(f'\nLAST 7 results per set (168): OPEN 2 {n2} = {100*n2/168:.1f}% (chance 20%), OPEN #1 {n1} = {100*n1/168:.1f}% (chance 10%)')
if FULL: print(f'EVERY round ({tot[0]}): OPEN 2 {tot[1]} = {100*tot[1]/tot[0]:.2f}%, OPEN #1 {tot[2]} = {100*tot[2]/tot[0]:.2f}%')
