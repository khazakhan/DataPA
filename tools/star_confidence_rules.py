"""Rank ★ conditions (all AND-combinations of up to 4 signals) on Sets 1-12, then show their Sets 13-24 result.
Usage: python3 tools/star_confidence_rules.py <star.pkl>"""
import sys, pickle, itertools, math
rows = pickle.load(open(sys.argv[1], 'rb'))
keys = list(rows[0][3])
learn = [r for r in rows if r[0] <= 12]; prove = [r for r in rows if r[0] > 12]
def ev(part, ks):
    s = [r for r in part if all(r[3][k] for k in ks)]
    return sum(r[4] for r in s), len(s)
base_l = ev(learn, []); base_p = ev(prove, [])
print(f'every candidate: learn {base_l[0]}/{base_l[1]} = {100*base_l[0]/base_l[1]:.2f}%, prove {100*base_p[0]/base_p[1]:.2f}% (one number, chance 1%)')
res = []
for n in range(1, 5):
    for ks in itertools.combinations(keys, n):
        h, m = ev(learn, ks)
        if m < 100: continue
        lo = (h + 0.5) / (m + 50)          # shrink small counts
        res.append((lo, ks, h, m))
res.sort(reverse=True)
print('| ★ condition (all true) | Learn 1-12 | Prove 13-24 |\n|---|---|---|')
for lo, ks, h, m in res[:15]:
    ph, pm = ev(prove, ks)
    print(f"| {' + '.join(ks)} | {h}/{m} = {100*h/m:.2f}% | {ph}/{pm} = {100*ph/max(pm,1):.2f}% |")
