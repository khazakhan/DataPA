import sys
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
n = 0
print('| Set | NEW FINAL 4 | Result | Hit |\n|---|---|---|---|')
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    r = [x for x in R if x.get('rank_all')][-int(sys.argv[1])]
    h = [v for v in S[:r['pos']] if v is not None]; ra = r['rank_all']; ep = h[-1]
    f4 = ra[:3] + [ep if r['rate'] >= 0.01 and ep not in ra[:3] else ra[3]]
    hit = r['result'] in f4; n += hit
    print(f"| {k:02d} | {' '.join(('**%02d**' % v) if v == r['result'] else '%02d' % v for v in f4)} | {r['result']:02d} | {'✓' if hit else '✗'} |")
print(f'| **All 24** | | | **{n} of 24** |')
