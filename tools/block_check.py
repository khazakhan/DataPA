import sys
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
T = {'FFF30': [0, 0], 'F4': [0, 0], 'V40': [0, 0]}
print('| Set | Cols | Block (row) results: FFF 30 ✓/✗ | FFF 30 | NEW FINAL 4 | VOTE 40 |\n|---|---|---|---|---|---|')
for k in range(1, 25):
    ncol = len(open(f'holdout_sets/set{k:02d}.txt').readline().split())
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    R = [x for x in R if x.get('rank_all')]
    rows = sorted({r['pos'] // ncol for r in R})[-4:]
    R = [r for r in R if r['pos'] // ncol in rows]
    cells = {}; f = [0, 0, 0]
    for r in R:
        h = [v for v in S[:r['pos']] if v is not None]
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        o, c = g['_oc2']['open'], g['_oc2']['close']; v = r['result']; ra = r['rank_all']; ep = h[-1]
        f4 = ra[:3] + [ep if r['rate'] >= 0.01 and ep not in ra[:3] else ra[3]]
        hf = v // 10 in o[:6] and v % 10 in c[:5]
        f[0] += hf; f[1] += v in f4; f[2] += v in ra[:40]
        cells.setdefault(r['pos'] // ncol, []).append(f"{v:02d}{'✓' if hf else '✗'}")
    n = len(R)
    for key, x in zip(('FFF30', 'F4', 'V40'), f): T[key][0] += x; T[key][1] += n
    print(f"| {k:02d} | {ncol} | {' / '.join(' '.join(cells[rw]) for rw in rows)} | **{f[0]} of {n}** | {f[1]} | {f[2]} |")
n = T['FFF30'][1]
print(f"| **All** | | {n} results | **{T['FFF30'][0]}** ({100*T['FFF30'][0]/n:.1f}%, chance {0.3*n:.0f}) | **{T['F4'][0]}** (chance {0.04*n:.1f}) | **{T['V40'][0]}** (chance {0.4*n:.0f}) |")
