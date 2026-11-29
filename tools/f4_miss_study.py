"""NEW FINAL 4 miss study (user 2026-11-29 'why it was missing, update missed candidates as fired/pass,
gap fill, boost NEW FINAL 4 ... at least 12 of 24 sets should pass').  Every round of the 24 sets:
where did the result sit when NEW FINAL 4 missed?  Hit rate of every place of the OPEN/CLOSE re-rank
(1-40) and of 'not in vote 40', per half.  Usage: python3 tools/f4_miss_study.py <f4deep.pkl>"""
import sys, pickle
D = pickle.load(open(sys.argv[1], 'rb'))
pos = {}; outp = [0, 0]; n = [0, 0]; epx = [[0, 0], [0, 0]]
for d in D:
    h = 0 if d['k'] <= 12 else 1; n[h] += 1
    op = {x: i for i, x in enumerate(d['o'])}; cp = {x: i for i, x in enumerate(d['c'])}; pool = d['pool']
    s = sorted(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v)))
    if d['res'] in s: x = pos.setdefault(s.index(d['res']), [0, 0]); x[h] += 1
    else: outp[h] += 1
    if d['res'] == d['ep']: epx[h][0 if d['rate'] >= 0.01 else 1] += 1
print(f'rounds: Sets 1-12 {n[0]}, Sets 13-24 {n[1]}; one place = 1% chance\n')
print('| Re-rank place | Sets 1-12 | Sets 13-24 |\n|---|---|---|')
for p in range(40):
    x = pos.get(p, [0, 0]); print(f'| {p+1} | {100*x[0]/n[0]:.2f}% | {100*x[1]/n[1]:.2f}% |')
print(f'| not in vote 40 (60 numbers) | {100*outp[0]/n[0]:.1f}% ({100*outp[0]/n[0]/60:.2f}% each) | {100*outp[1]/n[1]:.1f}% ({100*outp[1]/n[1]/60:.2f}% each) |')
for lo, hi in ((0, 4), (4, 8), (8, 12), (12, 20), (20, 40)):
    print(f'places {lo+1}-{hi}: ' + ' | '.join(f'{100*sum(pos.get(p,[0,0])[h] for p in range(lo,hi))/n[h]/(hi-lo):.2f}% each' for h in (0, 1)))
print('EP repeated (rate>=1% / <1%) learn', epx[0], 'prove', epx[1])
