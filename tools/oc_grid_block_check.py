"""FINAL 2 OPEN NO x CLOSE NC grid: hits in the last 7-result block of each of the 24 sets (user 2026-11-29).
Usage: python3 tools/oc_grid_block_check.py NO NC [blocks_back=1]"""
import sys
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
NO, NC = int(sys.argv[1]), int(sys.argv[2]); BK = int(sys.argv[3]) if len(sys.argv) > 3 else 1; CH = NO * NC / 100
print(f'| Set | Last block (7 results, ✅ = in OPEN {NO} x CLOSE {NC}) | Hits |\n|---|---|---|')
tot = 0; dist = {}
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    R = [x for x in R if x.get('rank_all')][-7 * BK:][:7]
    cells = []; n = 0
    for r in R:
        h = [v for v in S[:r['pos']] if v is not None]
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        o, c = g['_oc2']['open'], g['_oc2']['close']; t, u = divmod(r['result'], 10)
        hit = t in o[:NO] and u in c[:NC]; n += hit
        cells.append(f"**{r['result']:02d}**✅" if hit else f"{r['result']:02d}")
    tot += n; dist[n] = dist.get(n, 0) + 1
    print(f"| {k:02d} | {' '.join(cells)} | {n} |")
print(f'| **All 24** | 168 results | **{tot}** (chance {168*CH:.1f}) |')
print('\nSets by hits in the block: ' + ', '.join(f'{h} hits: {dist[h]}' for h in sorted(dist)))
