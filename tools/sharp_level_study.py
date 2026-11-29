"""SHARP PICK levels (user 2026-11-29 'by using all the methods and rules implement a sharp pick for new
final 4 ... strong pick, sharp pick').  tools/sharp2_study.py tried 21 single-number methods (NEW FINAL 4
slots, vote #1, EP, EP / ROOT followers, hot 30 / 100, gap, STRONG 20, family, OPEN x CLOSE best) with a
learn-chosen pick per repeat band: none beat the live SHARP PICK on Sets 13-24 (z -1.55).  What does work is
GRADING the EP repeat by how its digits sit in FINAL 2 OPEN / CLOSE and by the chart's repeat rate:
  ★★★ STAR   : EP repeat on, tens in OPEN 2, units = CLOSE #1 (the live ★ STAR)
  ★★  STRONG : EP repeat on, not STAR, (tens in OPEN 3 and units in CLOSE 3) or chart repeats >= 2%
  ★   SHARP  : EP repeat on, other rounds
  ·   PLAIN  : chart repeats < 1% -> NEW FINAL 4 #1
Every round of the 24 sets; learn 1-12 / prove 13-24 / quarters.  Usage: python3 tools/sharp_level_study.py <f4deep.pkl>"""
import sys, pickle
D = pickle.load(open(sys.argv[1], 'rb'))
def level(d):
    if d['rate'] < 0.01: return 'PLAIN'
    op = {x: i for i, x in enumerate(d['o'])}; cp = {x: i for i, x in enumerate(d['c'])}; t, u = divmod(d['ep'], 10)
    if op[t] <= 1 and cp[u] == 0: return 'STAR'
    if (op[t] <= 2 and cp[u] <= 2) or d['rate'] >= 0.02: return 'STRONG'
    return 'SHARP'
def pick(d):
    if d['rate'] >= 0.01: return d['ep']
    op = {x: i for i, x in enumerate(d['o'])}; cp = {x: i for i, x in enumerate(d['c'])}; pool = d['pool']
    return min(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v)))
S = {}
for d in D:
    L = level(d); x = S.setdefault(L, [[0, 0] for _ in range(4)]); q = (d['k'] - 1) // 6
    x[q][0] += pick(d) == d['res']; x[q][1] += 1
print('| Level | share of rounds | Sets 1-12 | Sets 13-24 | quarters 1-6 / 7-12 / 13-18 / 19-24 | all 24 | about 1 in |\n|---|---|---|---|---|---|---|')
n = len(D)
for L in ('STAR', 'STRONG', 'SHARP', 'PLAIN'):
    x = S[L]; a = lambda qs: (sum(x[q][0] for q in qs), sum(x[q][1] for q in qs))
    l, p, t = a((0, 1)), a((2, 3)), a((0, 1, 2, 3))
    print(f"| {L} | {100*t[1]/n:.1f}% | {l[0]}/{l[1]} = {100*l[0]/l[1]:.2f}% | {p[0]}/{p[1]} = {100*p[0]/p[1]:.2f}% | "
          + ' / '.join(f'{100*x[q][0]/x[q][1]:.2f}' for q in range(4)) + f" | {t[0]}/{t[1]} = {100*t[0]/t[1]:.2f}% | {t[1]/max(t[0],1):.0f} |")
