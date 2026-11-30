"""STAR 5 family hit check (user 2026-11-30 screenshot: 'check star 5 family hit per day').
From rrr_records/builder60_live.jsonl (every live AF round with a BHARAT BUILDER page and a result): the 15 STARs
(🟧 Saffron STAR 5 + ⬜ White STAR 5 + 🟩 Green STAR 5) and their families (chat_page.FAMILY, the Family column of the
STAR 5 family count table).  A round passes when the result is in the family of any STAR of that band.  Chance =
(numbers covered) / 100 for that round.  Usage: python3 tools/star5_family_check.py [last N]"""
import sys, json
sys.path.insert(0, 'tools')
from chat_page import FAMILY
R = [json.loads(l) for l in open('rrr_records/builder60_live.jsonl')]
R = [r for r in R if r.get('result') is not None and r.get('white5') and r.get('green5')]
N = int(sys.argv[1]) if len(sys.argv) > 1 else len(R)
mem = lambda stars: {v for v in range(100) if FAMILY[v] in {FAMILY[s] for s in stars}}
B = {'🟧 Saffron': 'star5', '⬜ White': 'white5', '🟩 Green': 'green5'}
tot = {b: [0, 0.0] for b in list(B) + ['All 15', 'STAR exact (15)']}
rows = []
for r in R[-N:]:
    cells = []
    for b, k in B.items():
        m = mem(r[k]); h = r['result'] in m; tot[b][0] += h; tot[b][1] += len(m) / 100; cells.append(('✅' if h else '❌') + f' ({len(m)})')
    m = mem(r['star5'] + r['white5'] + r['green5']); h = r['result'] in m; tot['All 15'][0] += h; tot['All 15'][1] += len(m) / 100
    s = set(r['star5'] + r['white5'] + r['green5']); e = r['result'] in s; tot['STAR exact (15)'][0] += e; tot['STAR exact (15)'][1] += len(s) / 100
    rows.append(f"| {r['round']} | {r['result']:02d} | " + ' | '.join(cells) + f" | {'✅' if h else '❌'} ({len(m)}) | {'✅' if e else '❌'} |")
print(f'Live rounds with all 3 STAR 5 rows and a result: {len(R)}; shown: last {N}\n')
print('| Round | Result | 🟧 Saffron family | ⬜ White family | 🟩 Green family | All 15 families | STAR exact |\n|---|---|---|---|---|---|---|')
print('\n'.join(rows[-10:] if N > 10 else rows))
print(f'\n| Over last {N} rounds | Hits | Rate | Chance (numbers covered) |\n|---|---|---|---|')
for b, (h, c) in tot.items():
    print(f'| {b} | {h}/{N} | {100*h/N:.1f}% | {100*c/N:.1f}% |')
