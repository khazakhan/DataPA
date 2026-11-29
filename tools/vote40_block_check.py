"""VOTE 40 (vote ranking top 40): hits in a 7-result block of each of the 24 sets (user 2026-11-29).
Usage: python3 tools/vote40_block_check.py [blocks_back=1] [--all]"""
import sys
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of
args = [a for a in sys.argv[1:] if not a.startswith('--')]; BK = int(args[0]) if args else 1
if '--all' in sys.argv:
    n = t = 0
    for k in range(1, 25):
        R = load(f'set{k:02d}'); rank_all_of(k, R)
        for r in R:
            if r.get('rank_all'): t += 1; n += r['result'] in r['rank_all'][:40]
    print(f'EVERY round ({t}): VOTE 40 {n} = {100*n/t:.2f}% (chance 40%)'); sys.exit()
print('| Set | Last block (7 results, ✅ = in VOTE 40) | Hits |\n|---|---|---|')
tot = 0; dist = {}
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R)
    R = [x for x in R if x.get('rank_all')][-7 * BK:][:7]
    n = 0; cells = []
    for r in R:
        hit = r['result'] in r['rank_all'][:40]; n += hit
        cells.append(f"**{r['result']:02d}**✅" if hit else f"{r['result']:02d}")
    tot += n; dist[n] = dist.get(n, 0) + 1
    print(f"| {k:02d} | {' '.join(cells)} | {n} |")
print(f'| **All 24** | 168 results | **{tot}** (chance 67.2) |')
print('\nSets by hits in the block: ' + ', '.join(f'{h} hits: {dist[h]}' for h in sorted(dist)))
