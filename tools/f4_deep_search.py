"""NEW FINAL 4 deep search (user 2026-11-29 'make more strong New Final 4', 'sharp pick').
Base = live rule: score = vote place/39*10 + 2*OPEN place + 2*CLOSE place (lower = better), slot-4 EP rule.
Adds weighted features greedily, CHOSEN ON SETS 1-12 ONLY, then proved once on Sets 13-24.
Reports all-4 hit rate and the #1 (sharp pick) hit rate.  Usage: f4_deep_search.py cache.pkl"""
import sys, pickle, math
D = pickle.load(open(sys.argv[1], 'rb'))
FN = ['gap/20', 'seen<=7', 'r30', 'r100/3', 'fol EP', 'fol ROOT', 'STRONG', 'family12']
def fx(f):
    gap, r30, r100, fol, folr, st, fam = f
    return (min(gap, 200) / 20, 1.0 if gap <= 7 else 0.0, r30, r100 / 3, fol, folr, st, fam)
for d in D:
    op = {x: i for i, x in enumerate(d['o'])}; cp = {x: i for i, x in enumerate(d['c'])}
    d['base'] = [i / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10] for i, v in enumerate(d['pool'])]
    d['X'] = [fx(f) for f in d['f']]
def pick(d, w):
    s = sorted(range(40), key=lambda i: (d['base'][i] + sum(a * b for a, b in zip(w, d['X'][i])), i))
    p = [d['pool'][i] for i in s]
    if d['rate'] >= 0.01: return [x for x in p if x != d['ep']][:3] + [d['ep']], p[0] if p[0] != d['ep'] else p[1]
    return p[:4], p[0]
def ev(w, part):
    n = h4 = h1 = 0
    for d in D:
        if (d['k'] <= 12) != (part == 'learn'): continue
        f4, one = pick(d, w); n += 1; h4 += d['res'] in f4; h1 += d['res'] == one
    return h4, h1, n
W0 = [0.0] * len(FN)
grid = [-4, -2, -1, -0.5, 0, 0.5, 1, 2, 4]
best = list(W0); bh = ev(best, 'learn')[0]
print('BASE learn', ev(W0, 'learn'), 'prove', ev(W0, 'prove'), flush=True)
for p in range(2):
    for j in range(len(FN)):
        for g in grid:
            w = list(best); w[j] = g
            h = ev(w, 'learn')[0]
            if h > bh: bh, best = h, w
        print(f'pass {p} {FN[j]}: w={best[j]} learn hits {bh}', flush=True)
print('CHOSEN weights', dict(zip(FN, best)))
for part in ('learn', 'prove'):
    a, b = ev(W0, part), ev(best, part)
    print(f'{part}: base 4={a[0]}/{a[2]}={100*a[0]/a[2]:.2f}% #1={a[1]} ({100*a[1]/a[2]:.2f}%) | new 4={b[0]}/{b[2]}={100*b[0]/b[2]:.2f}% #1={b[1]} ({100*b[1]/b[2]:.2f}%)')
# paired on prove
nb = nc = 0
for d in D:
    if d['k'] <= 12: continue
    x = d['res'] in pick(d, best)[0]; y = d['res'] in pick(d, W0)[0]; nb += x and not y; nc += y and not x
print(f'prove paired: new-only {nb}, base-only {nc}, z={(nb-nc)/math.sqrt(max(nb+nc,1)):.2f}')
for k in range(13, 25):
    S = [d for d in D if d['k'] == k]
    a = sum(d['res'] in pick(d, W0)[0] for d in S); b = sum(d['res'] in pick(d, best)[0] for d in S)
    print(f'set {k}: base {a} new {b} of {len(S)}')
pickle.dump(best, open(sys.argv[1] + '.w', 'wb'))
