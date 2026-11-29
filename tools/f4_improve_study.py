"""NEW FINAL 4 improvement study (user 2026-11-29: 'only New Final 4 improvisation').
Every round of the 24 sets; each rule sees only data before the round.  Current NEW FINAL 4 = vote top 3 + slot 4
(EP repeat when chart repeat rate >= 1%, else vote #4).  New rules re-rank the vote's top N with the FINAL 2
OPEN / CLOSE orders (live code).  Choose on Sets 1-12, prove on 13-24; paired test vs current.
Usage: python3 tools/f4_improve_study.py"""
import sys, math, itertools
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
recs = []
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    for r in R:
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50 or not r.get('rank_all'): continue
        g = {'_RRR3_PREV': {'flat': h}, '_vote_all': r['rank_all']}; exec(block, g)
        recs.append((k, r['rank_all'], g['_oc2']['open'], g['_oc2']['close'], h[-1], r['rate'], r['result']))
    print('set', k, file=sys.stderr, flush=True)
def cur(ra, o, c, ep, rate):
    return ra[:3] + [ep if rate >= 0.01 and ep not in ra[:3] else ra[3]]
def make(N, wv, wo, wc, keep_slot4):
    def f(ra, o, c, ep, rate):
        op = {d: i for i, d in enumerate(o)}; cp = {d: i for i, d in enumerate(c)}
        pool = ra[:N]
        s = sorted(pool, key=lambda v: (wv * pool.index(v) / max(N - 1, 1) * 10 + wo * op[v // 10] + wc * cp[v % 10], pool.index(v)))
        if keep_slot4 and rate >= 0.01:
            top = [x for x in s if x != ep][:3]; return top + [ep]
        return s[:4]
    return f
rules = {'CURRENT': cur}
for N, wv, wo, wc, ks in itertools.product((6, 8, 12, 20, 40), (1, 2, 4), (0, 1, 2), (0, 1, 2), (True, False)):
    if wo + wc == 0: continue
    rules[f'top{N} v{wv} o{wo} c{wc}{" +slot4" if ks else ""}'] = make(N, wv, wo, wc, ks)
res = {n: [[0, 0], [0, 0]] for n in rules}; pick = {n: [] for n in rules}
for k, ra, o, c, ep, rate, v in recs:
    j = 0 if k <= 12 else 1
    for n, f in rules.items():
        hit = v in f(ra, o, c, ep, rate); res[n][j][0] += hit; res[n][j][1] += 1
        if j == 1: pick[n].append(hit)
rows = sorted(res, key=lambda n: -res[n][0][0])
print('| Rule | Learn 1-12 | Prove 13-24 |\n|---|---|---|')
for n in ['CURRENT'] + [x for x in rows if x != 'CURRENT'][:15]:
    L, P = res[n]
    print(f'| {n} | {L[0]} / {L[1]} = {100*L[0]/L[1]:.2f}% | {P[0]} / {P[1]} = {100*P[0]/P[1]:.2f}% |')
best = [x for x in rows if x != 'CURRENT'][0]
w = sum(1 for a_, b_ in zip(pick[best], pick['CURRENT']) if a_ and not b_); l = sum(1 for a_, b_ in zip(pick[best], pick['CURRENT']) if b_ and not a_)
sets = {}
for (k, ra, o, c, ep, rate, v) in recs:
    if k > 12:
        x = sets.setdefault(k, [0, 0]); x[0] += v in rules[best](ra, o, c, ep, rate); x[1] += v in cur(ra, o, c, ep, rate)
print('proof sets new>cur / = / <:', sum(a>b for a,b in sets.values()), sum(a==b for a,b in sets.values()), sum(a<b for a,b in sets.values()), sets)
for key in ('CURRENT', best):
    for k0, k1 in ((1, 6), (7, 12), (13, 18), (19, 24)):
        hh = sum(v in rules[key](ra, o, c, ep, rate) for (k, ra, o, c, ep, rate, v) in recs if k0 <= k <= k1); nn = sum(1 for r in recs if k0 <= r[0] <= k1)
        print(key, f'sets {k0}-{k1}: {100*hh/nn:.2f}%')
print(f'\nLearn-chosen: {best}. Proof paired vs CURRENT: new-only hits {w}, current-only hits {l}, z = {(w - l) / math.sqrt(max(w + l, 1)):.2f}')
