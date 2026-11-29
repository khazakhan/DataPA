"""How many numbers per set are needed for 12+ of the 24 sets to pass on ONE day (user 2026-11-29 target).
List = NEW FINAL 4 -> OPEN 2 x CLOSE 5 grid -> rest of the OPEN/CLOSE re-rank of vote 40 -> all other
numbers by OPEN/CLOSE place.  Last 100 days of each set (day d = d-th result from the end).
Usage: python3 tools/oneday_size_check.py <f4deep.pkl>"""
import sys, pickle
D = pickle.load(open(sys.argv[1], 'rb'))
by = {}
for d in D:
    op = {x: i for i, x in enumerate(d['o'])}; cp = {x: i for i, x in enumerate(d['c'])}; pool = d['pool']
    s = sorted(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v)))
    f4 = [x for x in s if x != d['ep']][:3] + [d['ep']] if d['rate'] >= 0.01 else s[:4]
    order = list(dict.fromkeys(f4 + [t * 10 + u for t in d['o'][:2] for u in d['c'][:5]] + s
                               + sorted(range(100), key=lambda v: (op[v // 10] + cp[v % 10], v))))
    by.setdefault(d['k'], []).append(order.index(d['res']) + 1)
print('| Numbers per set | every round | avg sets passing per day (last 100 days) | days with 12+ of 24 | chance avg |\n|---|---|---|---|---|')
for N in (4, 10, 20, 30, 40, 45, 50, 55, 60):
    allr = sum(p <= N for L in by.values() for p in L) / sum(len(L) for L in by.values())
    days = [sum(L[-b] <= N for L in by.values()) for b in range(1, 101)]
    print(f'| {N} | {100*allr:.1f}% | {sum(days)/100:.1f} | {sum(x >= 12 for x in days)} of 100 | {0.24*N:.1f} |')
