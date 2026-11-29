"""NEW FINAL 4 passes on the last day (last result of each of the 24 sets), plus last 2nd / 3rd day
(user 2026-11-29 'calculate new final 4 passes for last day').  Usage: python3 tools/f4_lastday_check.py"""
import sys
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
def new4(ra, o, c, ep, rate):
    op = {d: i for i, d in enumerate(o)}; cp = {d: i for i, d in enumerate(c)}; pool = ra[:40]
    s = sorted(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v)))
    return [x for x in s if x != ep][:3] + [ep] if rate >= 0.01 else s[:4]
rows = []; tot = [0, 0, 0]
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    R = [x for x in R if x.get('rank_all')][-3:]
    cells = []
    for j, r in enumerate(reversed(R)):
        h = [v for v in S[:r['pos']] if v is not None]
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        f4 = new4(r['rank_all'], g['_oc2']['open'], g['_oc2']['close'], h[-1], r['rate'])
        hit = r['result'] in f4; tot[j] += hit
        cells.append((' '.join(f'{v:02d}' for v in f4), f"**{r['result']:02d}** ✅ #{f4.index(r['result'])+1}" if hit else f"{r['result']:02d} ❌"))
    rows.append(f"| {k:02d} | {cells[0][0]} | {cells[0][1]} | {cells[1][1]} | {cells[2][1]} |")
print('| Set | NEW FINAL 4 (last day) | Last day result | Last 2nd day | Last 3rd day |\n|---|---|---|---|---|')
print('\n'.join(rows))
print(f'| **Passes** | | **{tot[0]} of 24** | **{tot[1]} of 24** | **{tot[2]} of 24** |')
print(f'\nChance per day: 24 x 4% = 0.96.  Three days together: {sum(tot)} of 72 (chance 2.9).')
