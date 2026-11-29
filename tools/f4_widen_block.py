"""How many of the 24 sets get at least one pass in a 7-result block, for NEW FINAL 4 widened to N numbers
(N = 4 .. 20, NEW FINAL 4 then the next OPEN/CLOSE re-rank places) - user 2026-11-29 target 'at least 12 of
24 sets should pass'.  Blocks counted back from each set's end; average over the last 20 blocks, plus last block.
Usage: python3 tools/f4_widen_block.py <f4deep.pkl>"""
import sys, pickle
D = pickle.load(open(sys.argv[1], 'rb'))
bys = {}
for d in D:
    op = {x: i for i, x in enumerate(d['o'])}; cp = {x: i for i, x in enumerate(d['c'])}; pool = d['pool']
    s = sorted(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v)))
    f4 = [x for x in s if x != d['ep']][:3] + [d['ep']] if d['rate'] >= 0.01 else s[:4]
    order = f4 + [x for x in s if x not in f4]
    bys.setdefault(d['k'], []).append((order, d['res']))
print('| Numbers | every round | sets with 1+ pass, last block | avg sets with 1+ pass, last 20 blocks | blocks (of 20) with 12+ sets passing |\n|---|---|---|---|---|')
for N in (4, 6, 8, 10, 12, 14, 16, 20):
    allh = sum(r in o[:N] for L in bys.values() for o, r in L); alln = sum(len(L) for L in bys.values())
    per = []
    for b in range(1, 21):
        c = 0
        for k, L in bys.items():
            blk = L[-7 * b:][:7] if b > 1 else L[-7:]
            c += any(r in o[:N] for o, r in blk)
        per.append(c)
    print(f'| {N} | {100*allh/alln:.2f}% | {per[0]} of 24 | {sum(per)/20:.1f} of 24 | {sum(x >= 12 for x in per)} |')
