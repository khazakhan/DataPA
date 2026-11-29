"""FINAL 2 OPEN x CLOSE grid (OPEN NO x CLOSE NC, args: NO NC [--full]) on the 24 sets: last day, 2nd/3rd day, last 7 per set,
every round with --full (user 2026-11-29). Chance: OPEN x CLOSE 4%, CLOSE 2 20%, OPEN#1xCLOSE#1 1%."""
import sys
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
FULL = "--full" in sys.argv
NO, NC = int(sys.argv[1]), int(sys.argv[2]); N = NO * NC; CH = N / 100
rows = {}; tot = [0, 0, 0, 0]
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    R = [x for x in R if x.get('rank_all')]
    out = []
    for i, r in enumerate(R):
        if not FULL and i < len(R) - 7: continue
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50: continue
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        o, c = g['_oc2']['open'], g['_oc2']['close']; t, u = divmod(r['result'], 10)
        oc = t in o[:NO] and u in c[:NC]; cl = u in c[:2]; one = t == o[0] and u == c[0]
        out.append((r['result'], [10*x+y for x in o[:NO] for y in c[:NC]], oc, cl, one))
        tot[0] += 1; tot[1] += oc; tot[2] += cl; tot[3] += one
    rows[k] = out
for d, name in ((1, 'LAST DAY'), (2, 'LAST 2nd DAY'), (3, 'LAST 3rd DAY')):
    print(f'\n### {name} (one result per set)\n\n| Set | Result | OPEN {NO} x CLOSE {NC} ({N}) | pass | CLOSE 2 pass |\n|---|---|---|---|---|')
    n = nc = 0
    for k in range(1, 25):
        res, four, oc, cl, one = rows[k][-d]; n += oc; nc += cl
        print(f"| {k:02d} | {res:02d} | {' '.join(('**%02d**' % v) if v == res else '%02d' % v for v in four)} | {'✅' if oc else '·'} | {'✅' if cl else '·'} |")
    print(f'| **All 24** | | | **{n} of 24** (chance {24*CH:.1f}) | **{nc} of 24** (chance 4.8) |')
L = [x for k in rows for x in rows[k][-7:]]
print(f'\nLAST 7 results per set ({len(L)}): OPEN {NO} x CLOSE {NC} {sum(x[2] for x in L)} (chance {CH*len(L):.1f}), CLOSE 2 {sum(x[3] for x in L)} (chance {0.2*len(L):.1f})')
if FULL: print(f'EVERY round ({tot[0]}): OPEN {NO} x CLOSE {NC} {tot[1]} = {100*tot[1]/tot[0]:.2f}% (chance {100*CH:.0f}%), CLOSE 2 {tot[2]} = {100*tot[2]/tot[0]:.2f}%, OPEN#1xCLOSE#1 {tot[3]} = {100*tot[3]/tot[0]:.2f}% (chance 1%)')
