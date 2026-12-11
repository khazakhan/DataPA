"""MASTER 16 test (user 2026-12-11, screenshot 'NEW OCJP FINAL 4 master row 91 | cut/-2 | c-2/c-1'): the 4 operations of the
MASTER row (2 on EP, 2 on ROOT) used as 4 OPEN shifts x 4 CLOSE shifts -> 16 numbers.  Example EP 43, ROOT 67, MASTER 91:
shifts cut(+5), -2(+8), c-2(+3), c-1(+4) -> OPEN 9 2 7 8 x CLOSE 8 1 6 7.
MASTER = NEW FINAL 4 #1 (vote 40 re-ranked by OPEN/CLOSE, tools/f4_lastday_check.py new4); ROOT = the number that followed the
earlier appearance of EP.  All 54,709 saved rounds (f4deep.pkl), each only from data before the round.  Chance = size/100."""
import pickle, sys, collections, numpy as np
sys.path.insert(0, 'tools')
from openclose_study import seq_of
D = pickle.load(open(sys.argv[1] if len(sys.argv) > 1 else '/home/khazakhan/.cache/datascinceanal/f4deep.pkl', 'rb'))
by = collections.defaultdict(list)
for x in D: by[x['k']].append(x)
def master(x):
    o, c, pool, ep = x['o'], x['c'], list(x['pool'])[:40], int(x['ep'])
    op = {d: i for i, d in enumerate(o)}; cp = {d: i for i, d in enumerate(c)}
    s = sorted(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v)))
    return [v for v in s if v != ep][0] if x['rate'] >= 0.01 else s[0]
def grid(base, sh): return {(base // 10 + a) % 10 * 10 + (base % 10 + b) % 10 for a in sh for b in sh}
st = {k: collections.defaultdict(lambda: [0, 0, 0.0]) for k in ('ALL', 'LAST YEAR')}
for k, R in by.items():
    S = [v for v in seq_of(int(k)) if v is not None]; rs_ = [int(x['res']) for x in R]
    off = next((o for o in range(len(S) - len(rs_) + 1) if S[o:o + len(rs_)] == rs_), None)   # exact alignment (fixed 2026-12-11)
    if off is None: continue
    for i, x in enumerate(R):
        h = S[:off + i]; ep = h[-1]; res = int(x['res'])
        assert ep == int(x['ep'])
        j = max((t for t in range(len(h) - 1) if h[t] == ep), default=None)
        if j is None: continue
        root = h[j + 1]; m = master(x)
        sh = [(m // 10 - ep // 10) % 10, (m % 10 - ep % 10) % 10, (m // 10 - root // 10) % 10, (m % 10 - root % 10) % 10]
        L = {'MASTER only (1)': {m}, '16 on EP (user rule)': grid(ep, sh), '16 on ROOT': grid(root, sh), '16 on MASTER': grid(m, sh)}
        L['EP 16 + ROOT 16 (union)'] = L['16 on EP (user rule)'] | L['16 on ROOT']
        for per in ('ALL',) + (('LAST YEAR',) if i >= len(R) - 300 else ()):
            for name, Lst in L.items():
                a = st[per][name]; a[0] += res in Lst; a[1] += 1; a[2] += len(Lst)
out = ['# MASTER 16 test – 4 MASTER operations as 4 OPEN x 4 CLOSE', '']
for per, T in st.items():
    out += [f'## {per}', '', '| List | Rounds | Held | Rate | Avg size | Chance (size) | Gain |', '|---|---|---|---|---|---|---|']
    for name, (h, n, sz) in T.items():
        out.append(f'| {name} | {n} | {h} | {h/n*100:.2f}% | {sz/n:.1f} | {sz/n:.2f}% | {h/n*100 - sz/n:+.2f} |')
    out.append('')
open('spl/master16_test.md', 'w').write('\n'.join(out)); print('\n'.join(out))
