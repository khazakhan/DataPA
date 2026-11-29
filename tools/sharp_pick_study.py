"""SHARP PICK (user 2026-11-29 'continuously work on sharp pick found from new final 4'): which single
NEW FINAL 4 number to back.  Candidate = EP repeat when the chart repeats >= 1% (slot-4 rule on), else #1.
Every round of the 24 sets, learn 1-12 / prove 13-24, quarters, paired z, rule-on rounds only."""
import sys, pickle, math
D = pickle.load(open(sys.argv[1], 'rb'))
Q = {}; on = {'n': 0, 'ep': 0, 'one': 0}; nb = nc = 0
for d in D:
    op = {x: i for i, x in enumerate(d['o'])}; cp = {x: i for i, x in enumerate(d['c'])}; pool = d['pool']
    pi = lambda v: pool.index(v) if v in pool else 99
    s = sorted(pool, key=lambda v: (pi(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pi(v)))
    f4 = [x for x in s if x != d['ep']][:3] + [d['ep']] if d['rate'] >= 0.01 else s[:4]
    sharp = d['ep'] if d['rate'] >= 0.01 else f4[0]
    a, b = d['res'] == sharp, d['res'] == f4[0]; nb += a and not b; nc += b and not a
    q = (d['k'] - 1) // 6; x = Q.setdefault(q, [0, 0, 0]); x[0] += a; x[1] += b; x[2] += 1
    if d['rate'] >= 0.01: on['n'] += 1; on['ep'] += a; on['one'] += b
for q in sorted(Q):
    x = Q[q]; print(f'Sets {6*q+1}-{6*q+6}: SHARP {x[0]} = {100*x[0]/x[2]:.2f}%  live #1 {x[1]} = {100*x[1]/x[2]:.2f}%  (n {x[2]})')
for nm, ks in (('learn 1-12', (0, 1)), ('prove 13-24', (2, 3)), ('all 24', (0, 1, 2, 3))):
    a = sum(Q[q][0] for q in ks); b = sum(Q[q][1] for q in ks); n = sum(Q[q][2] for q in ks)
    print(f'{nm}: SHARP {a} = {100*a/n:.2f}%  live #1 {b} = {100*b/n:.2f}%  chance 1%')
print(f'paired: sharp-only {nb}, #1-only {nc}, z = {(nb-nc)/math.sqrt(nb+nc):.2f}')
print(f"rounds with the slot-4 rule on: {on['n']} ({100*on['n']/len(D):.0f}%): EP repeat {on['ep']} = {100*on['ep']/on['n']:.2f}%, #1 {on['one']} = {100*on['one']/on['n']:.2f}%")
