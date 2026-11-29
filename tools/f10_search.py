"""NEW FINAL 10 best-fill search (user 2026-11-29 'best performance for new final 10 ... at least 12 sets pass').
NEW FINAL 4 fixed; slots 5-10 filled by different methods.  Chosen on Sets 1-12, proved on 13-24; also
last day (24 rounds) and sets with 1+ pass per 7-result block (avg last 20 blocks).
Usage: python3 tools/f10_search.py <f4deep.pkl>"""
import sys, pickle, math
D = pickle.load(open(sys.argv[1], 'rb'))
def mk(d):
    op = {x: i for i, x in enumerate(d['o'])}; cp = {x: i for i, x in enumerate(d['c'])}; pool = d['pool']; F = dict(zip(pool, d['f']))
    key = lambda wv, wo, wc: (lambda v: (wv * pool.index(v) / 39 * 10 + wo * op[v // 10] + wc * cp[v % 10], pool.index(v)))
    s = sorted(pool, key=key(1, 2, 2))
    f4 = [x for x in s if x != d['ep']][:3] + [d['ep']] if d['rate'] >= 0.01 else s[:4]
    rest = lambda order: f4 + [x for x in order if x not in f4][:6]
    grid = [t * 10 + u for t in d['o'][:2] for u in d['c'][:5]]
    M = {'LIVE: re-rank 5-10': rest(s), 'vote order 5-10': rest(pool),
         'OPEN 2 x CLOSE 5 grid': rest(grid), 'OPEN/CLOSE only (no vote)': rest(sorted(pool, key=key(0, 1, 1))),
         're-rank v1 o3 c3': rest(sorted(pool, key=key(1, 3, 3))), 're-rank v2 o2 c2': rest(sorted(pool, key=key(2, 2, 2))),
         're-rank v1 o2 c4': rest(sorted(pool, key=key(1, 2, 4))), 're-rank v1 o4 c2': rest(sorted(pool, key=key(1, 4, 2))),
         'hot 100 in top 20': rest(sorted(s[:20], key=lambda v: -F[v][2])), 'shortest gap in top 20': rest(sorted(s[:20], key=lambda v: F[v][0])),
         'EP followers in top 20': rest(sorted(s[:20], key=lambda v: -F[v][3])),
         'F4 family (cut / reverse) first': rest([y for x in f4 for y in (x % 10 * 10 + x // 10, (x // 10 + 5) % 10 * 10 + (x % 10 + 5) % 10)] + s)}
    return M
R = [(d['k'], d['res'], mk(d)) for d in D]
names = list(R[0][2]); by = {}
for i, r in enumerate(R): by.setdefault(r[0], []).append(i)
print('| Fill for slots 5-10 | Sets 1-12 | Sets 13-24 | last day (of 24) | sets passing per 7-block, avg last 20 |\n|---|---|---|---|---|')
res = {}
for n in names:
    hl = sum(r[1] in r[2][n] for r in R if r[0] <= 12) / sum(r[0] <= 12 for r in R)
    hp = sum(r[1] in r[2][n] for r in R if r[0] > 12) / sum(r[0] > 12 for r in R)
    ld = sum(R[by[k][-1]][1] in R[by[k][-1]][2][n] for k in by)
    blk = sum(sum(any(R[i][1] in R[i][2][n] for i in by[k][-7 * b:][:7]) for k in by) for b in range(1, 21)) / 20
    res[n] = hl; print(f'| {n} | {100*hl:.2f}% | {100*hp:.2f}% | {ld} | {blk:.1f} |')
b = max(names, key=lambda n: res[n]); print(f'\nLearn-chosen: {b}')
w = sum(r[1] in r[2][b] and r[1] not in r[2]['LIVE: re-rank 5-10'] for r in R if r[0] > 12)
l = sum(r[1] not in r[2][b] and r[1] in r[2]['LIVE: re-rank 5-10'] for r in R if r[0] > 12)
print(f'prove paired vs LIVE: +{w} / -{l}, z = {(w-l)/math.sqrt(max(w+l,1)):.2f}')
