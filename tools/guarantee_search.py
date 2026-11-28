"""Guaranteed-number search, step 2.  Searches AND-rules of 1-5 signals for the highest hit precision of ONE number.
Three-way split so the search cannot fool itself:  SEARCH on Sets 1-8, FILTER on Sets 9-16, FINAL TEST once on 17-24.
Score = Wilson 95% lower bound of precision (rules that fire rarely cannot win by luck).
Usage: python3 tools/guarantee_search.py [--min 500]"""
import numpy as np, math, itertools, sys
d = np.load('holdout_sets/guarantee_features.npz', allow_pickle=False)
X, y, st, rid, names = d['X'], d['y'], d['set'], d['rid'], [str(s) for s in d['names']]
nf = X.shape[1]
parts = {'A': st <= 8, 'B': (st >= 9) & (st <= 16), 'C': st >= 17}
P = {}
for p, m in parts.items():
    Xp = X[m]; yp = y[m]
    P[p] = (np.packbits(Xp, axis=0).T.copy(), np.packbits(yp), int(m.sum()), int(yp.sum()))   # feature-major bytes
def wil(h, n, z=1.96):
    if n == 0: return 0.0
    ph = h / n; den = 1 + z * z / n
    return (ph + z * z / (2 * n) - z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))) / den
def ev(p, fs):
    Fb, yb, n, _ = P[p]; m = Fb[fs[0]]
    for f in fs[1:]: m = m & Fb[f]
    return int(np.bitwise_count(m & yb).sum()), int(np.bitwise_count(m).sum())
nr = {p: len(np.unique(rid[m])) for p, m in parts.items()}
print(f"rows: A {P['A'][2]} B {P['B'][2]} C {P['C'][2]}; rounds A {nr['A']} B {nr['B']} C {nr['C']}; base precision 1%")
MIN = int(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 40
cand = {}
for i in range(nf):
    h, n = ev('A', [i])
    if n >= MIN: cand[(i,)] = (wil(h, n), h, n)
pairs = {}
for i, j in itertools.combinations(range(nf), 2):
    h, n = ev('A', [i, j])
    if n >= MIN: pairs[(i, j)] = (wil(h, n), h, n)
cand.update(pairs)
print(f'singles+pairs scored: {len(cand)}', file=sys.stderr, flush=True)
top_pairs = sorted(pairs, key=lambda k: -pairs[k][0])[:1500]
for (i, j) in top_pairs:
    for l in range(nf):
        if l in (i, j): continue
        key = tuple(sorted((i, j, l)))
        if key in cand: continue
        h, n = ev('A', list(key))
        if n >= MIN: cand[key] = (wil(h, n), h, n)
print(f'+triples: {len(cand)}', file=sys.stderr, flush=True)
# greedy extension to 4 and 5 signals from the best 300 triples
tops = sorted([k for k in cand if len(k) == 3], key=lambda k: -cand[k][0])[:300]
for size in (4, 5):
    new = []
    for key in tops:
        for l in range(nf):
            if l in key: continue
            k2 = tuple(sorted(key + (l,)))
            if k2 in cand: continue
            h, n = ev('A', list(k2))
            if n >= MIN: cand[k2] = (wil(h, n), h, n); new.append(k2)
    tops = sorted(new, key=lambda k: -cand[k][0])[:300]
    print(f'+size {size}: {len(cand)}', file=sys.stderr, flush=True)
best = sorted(cand, key=lambda k: -cand[k][0])[:400]
rowsB = []
for k in best:
    hb, nb = ev('B', list(k)); rowsB.append((wil(hb, nb), k, hb, nb))
rowsB.sort(reverse=True)
print('\n### Top 25 after SEARCH (1-8) and FILTER (9-16); FINAL TEST (17-24) shown once')
print('| Rule (all true) | Search 1-8 | Filter 9-16 | FINAL 17-24 | Fires per 100 rounds (17-24) |\n|---|---|---|---|---|')
for wb, k, hb, nb in rowsB[:25]:
    _, ha, na = cand[k]; hc, nc = ev('C', list(k))
    print(f"| {' + '.join(names[i] for i in k)} | {ha}/{na} = {100*ha/na:.1f}% | {hb}/{nb} = {100*hb/max(nb,1):.1f}% "
          f"| **{hc}/{nc} = {100*hc/max(nc,1):.1f}%** | {100*nc/nr['C']:.1f} |")
# best by raw precision in search (to show what 'looks guaranteed' does later)
print('\n### Highest raw precision in SEARCH (min 40 fires) and what happened later')
print('| Rule | Search 1-8 | Filter 9-16 | FINAL 17-24 |\n|---|---|---|---|')
for k in sorted(cand, key=lambda k: -(cand[k][1] / cand[k][2]))[:10]:
    _, ha, na = cand[k]; hb, nb = ev('B', list(k)); hc, nc = ev('C', list(k))
    print(f"| {' + '.join(names[i] for i in k)} | {ha}/{na} = {100*ha/na:.1f}% | {hb}/{nb} = {100*hb/max(nb,1):.1f}% | {hc}/{nc} = {100*hc/max(nc,1):.1f}% |")
