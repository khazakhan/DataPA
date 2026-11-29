"""NEW FINAL 4 (vote top 40 re-ranked by OPEN/CLOSE, slot-4 EP repeat rule) and the old version:
hits in a 7-result block of each of the 24 sets (user 2026-11-29).  Usage: f4_block_check.py [blocks_back=1]"""
import sys
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
BK = int(sys.argv[1]) if len(sys.argv) > 1 else 1
def new4(ra, o, c, ep, rate):
    op = {d: i for i, d in enumerate(o)}; cp = {d: i for i, d in enumerate(c)}; pool = ra[:40]
    s = sorted(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v)))
    return [x for x in s if x != ep][:3] + [ep] if rate >= 0.01 else s[:4]
def old4(ra, ep, rate):
    return ra[:3] + [ep if rate >= 0.01 and ep not in ra[:3] else ra[3]]
print('| Set | Last block (7 results, ✅ = in NEW FINAL 4, #rank) | NEW F4 | old F4 |\n|---|---|---|---|')
tot = old = 0; dist = {}
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    R = [x for x in R if x.get('rank_all')][-7 * BK:][:7]
    n = m = 0; cells = []
    for r in R:
        h = [v for v in S[:r['pos']] if v is not None]
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        f4 = new4(r['rank_all'], g['_oc2']['open'], g['_oc2']['close'], h[-1], r['rate'])
        hit = r['result'] in f4; n += hit; m += r['result'] in old4(r['rank_all'], h[-1], r['rate'])
        cells.append(f"**{r['result']:02d}**✅#{f4.index(r['result'])+1}" if hit else f"{r['result']:02d}")
    tot += n; old += m; dist[n] = dist.get(n, 0) + 1
    print(f"| {k:02d} | {' '.join(cells)} | {n} | {m} |")
print(f'| **All 24** | 168 results | **{tot}** (chance 6.7) | {old} |')
print('\nSets by NEW FINAL 4 hits in the block: ' + ', '.join(f'{h} hits: {dist[h]}' for h in sorted(dist)))
