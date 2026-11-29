import sys
from collections import Counter
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
per = {}
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    R = [x for x in R if x.get('rank_all')]; hs = []
    for r in R:
        h = [v for v in S[:r['pos']] if v is not None]; ra = r['rank_all']; ep = h[-1]
        f4 = ra[:3] + [ep if r['rate'] >= 0.01 and ep not in ra[:3] else ra[3]]
        hs.append(r['result'] in f4)
    per[k] = hs[::-1]          # day 1 = last
D = min(len(v) for v in per.values())
day = [sum(per[k][d] for k in per) for d in range(D)]
c = Counter(day)
print('days with all 24 sets:', D, ' total hits', sum(day), ' avg per day %.2f' % (sum(day) / D))
for n in sorted(c): print(f'{n} hits: {c[n]} days ({100*c[n]/D:.1f}%)')
print('at least 1 hit: %.1f%% of days' % (100 * sum(1 for x in day if x) / D))
