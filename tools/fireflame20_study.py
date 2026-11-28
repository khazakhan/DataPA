"""FIRE-FLAME-FROM 20 study (user 2026-11-29: '20 numbers, result should be inside each round').
Every round of the 24 sets, live code for OPEN/CLOSE orders + the vote ranking (rank_all).  Ways to pick 20 numbers;
chance 20%.  Learn Sets 1-12, prove Sets 13-24.  Usage: python3 tools/fireflame20_study.py"""
import sys, math, itertools
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
def methods(o, c, ra, h):
    rk = {v: i for i, v in enumerate(ra)}; R = lambda v: rk.get(v, 100)
    op = {d: i for i, d in enumerate(o)}; cp = {d: i for i, d in enumerate(c)}
    M = {}
    M['vote top 20'] = ra[:20]
    oc16 = [t * 10 + u for t in o[:4] for u in c[:4]]
    M['OPEN4xCLOSE4 + vote'] = oc16 + [v for v in ra if v not in oc16][:4]
    M['OPEN4 x CLOSE5'] = [t * 10 + u for t in o[:4] for u in c[:5]]
    M['OPEN5 x CLOSE4'] = [t * 10 + u for t in o[:5] for u in c[:4]]
    M['OPEN2 x all units'] = [t * 10 + u for t in o[:2] for u in range(10)]
    for wv, wo, wc in itertools.product((0, 1, 2, 3), (0, 1, 2, 3), (0, 1, 2)):
        if wv + wo + wc == 0: continue
        s = sorted(range(100), key=lambda v: (wv * R(v) / 10 + wo * op[v // 10] + wc * cp[v % 10], R(v)))
        M[f'score v{wv} o{wo} c{wc}'] = s[:20]
    return M
res = {}
for k in range(1, 25):
    R_ = load(f'set{k:02d}'); rank_all_of(k, R_); S = seq_of(k)
    for r in R_:
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50 or not r.get('rank_all'): continue
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        for nm, L in methods(g['_oc2']['open'], g['_oc2']['close'], r['rank_all'], h).items():
            assert len(set(L)) == 20, nm
            x = res.setdefault(nm, {}).setdefault(k, [0, 0]); x[0] += r['result'] in L; x[1] += 1
rows = []
for nm, per in res.items():
    L = [sum(per[k][j] for k in range(1, 13)) for j in (0, 1)]; P = [sum(per[k][j] for k in range(13, 25)) for j in (0, 1)]
    above = sum(1 for k in range(13, 25) if per[k][0] / per[k][1] > 0.2)
    rows.append((L[0] / L[1], nm, P[0] / P[1], above, L, P))
rows.sort(reverse=True)
print('| Way to pick 20 | Learn 1-12 | Prove 13-24 | Proof sets above 20% |\n|---|---|---|---|')
for l, nm, p, ab, L, P in rows[:15]:
    print(f'| {nm} | {100*l:.2f}% | {100*p:.2f}% ({P[0]} of {P[1]}) | {ab} of 12 |')
for l, nm, p, ab, L, P in rows:
    if not nm.startswith('score'): print(f'| {nm} | {100*l:.2f}% | {100*p:.2f}% | {ab} of 12 |')
