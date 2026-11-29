"""🎯 SHARP PICK passes in a 7-result block of each of the 24 sets (user 2026-11-29 'calculate sharp pick
passes for last block').  Pick = EP repeat when the chart repeats >= 1%, else NEW FINAL 4 #1; level as on the
page (★★★ STAR / ★★ STRONG / ★ SHARP / · PLAIN, tools/sharp_level_study.py).
Usage: python3 tools/sharp_block_check.py [blocks_back=1] [--sum N]  (--sum N = totals for the last N blocks)"""
import sys
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
args = [x for x in sys.argv[1:] if not x.startswith('--')]
BK = int(args[0]) if args else 1
NS = int(sys.argv[sys.argv.index('--sum') + 1]) if '--sum' in sys.argv else 0
def sharp(ra, o, c, ep, rate):
    op = {d: i for i, d in enumerate(o)}; cp = {d: i for i, d in enumerate(c)}; pool = ra[:40]
    if rate < 0.01:
        return min(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v))), '·'
    t, u = divmod(ep, 10)
    lv = '★★★' if op[t] <= 1 and cp[u] == 0 else '★★' if (op[t] <= 2 and cp[u] <= 2) or rate >= 0.02 else '★'
    return ep, lv
def run(bk, show):
    tot = 0; rows = []; L = {}
    for k in range(1, 25):
        R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
        R = [x for x in R if x.get('rank_all')][-7 * bk:][:7]
        n = 0; cells = []
        for r in R:
            h = [v for v in S[:r['pos']] if v is not None]
            g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
            v, lv = sharp(r['rank_all'], g['_oc2']['open'], g['_oc2']['close'], h[-1], r['rate'])
            hit = v == r['result']; n += hit; x = L.setdefault(lv, [0, 0]); x[0] += hit; x[1] += 1
            cells.append(f"{v:02d}{lv}→**{r['result']:02d}✅**" if hit else f"{v:02d}{lv}→{r['result']:02d}")
        tot += n; rows.append(f"| {k:02d} | {' · '.join(cells)} | {n} |")
    if show:
        print('| Set | Last block: SHARP PICK (level) → result, ✅ = passed | Passes |\n|---|---|---|')
        print('\n'.join(rows)); print(f'| **All 24** | 168 rounds | **{tot}** (chance 1.7) |')
        print('\nBy level: ' + ', '.join(f"{lv} {x[0]} of {x[1]}" for lv, x in sorted(L.items(), key=lambda t: -len(t[0]))))
    return tot
if NS:
    t = [run(i, False) for i in range(1, NS + 1)]
    print(f'Last {NS} blocks (newest first): ' + ' '.join(map(str, t)) + f'; total {sum(t)} of {168*NS} = {100*sum(t)/(168*NS):.2f}% (chance 1%)')
else:
    run(BK, True)
