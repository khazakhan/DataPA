"""MegaStar / PowerStar check on Sets 01-24 (user 2026-12-11 'have you checked the hit pass for megastar and powerstar').
MegaStar = OCJP FINAL 4 #1, PowerStar = #2 (DataProcessing.py, box beside table 4).  For each saved lists day, cut each set's
chart at the saved n_results, run the page, read the two stars, check against the saved result.  Chance = 1% each, 2% either.
Usage: python3 tools/stars_check.py DAY [DAY ...]"""
import os, sys, json, re, tempfile, subprocess
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import importlib.util as _u
_sp = _u.spec_from_file_location('day24', 'tools/day24.py'); d = _u.module_from_spec(_sp); _a = sys.argv; sys.argv = ['x']; _sp.loader.exec_module(d); sys.argv = _a
def one(a):
    day, s, n, res = a
    toks = [t for r in d.rows(s) for t in r if re.fullmatch(r'\d\d|\*\*', t)]
    k = 0; cut = None
    for i, t in enumerate(toks):
        if t != '**': k += 1
        if k == n: cut = i + 1; break
    if cut is None: return a, None
    nxt = next((t for t in toks[cut:] if t != '**'), None)
    if nxt != f'{int(res):02d}': return a, None
    h = toks[:cut]
    while h and h[-1] == '**': h.pop()
    fd, f = tempfile.mkstemp(suffix='.txt'); os.close(fd)
    open(f, 'w').write('\n'.join('    '.join(h[i:i + 7]) for i in range(0, len(h), 7)) + '\nEND\n')
    try:
        out = subprocess.run([sys.executable, 'DataProcessing.py'], stdin=open(f), capture_output=True, text=True,
                             env=dict(os.environ, CHAT_PAGE_OFF='1', COLUMNS='230'), timeout=1800).stdout
        m = re.search(r'MegaStar\s*│\s*(\d\d)', out); p = re.search(r'PowerStar\s*│\s*(\d\d)', out)
        return a, (m and int(m.group(1)), p and int(p.group(1)))
    finally: os.remove(f)
jobs = []
for day in sys.argv[1:]:
    P = json.load(open(f'day24/lists/{day}.json'))
    for s in d.SETS:
        r = P.get(s)
        if isinstance(r, dict) and r.get('result') not in (None, '**') and r.get('n_results'): jobs.append((day, s, r['n_results'], r['result']))
with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, jobs))
subprocess.run(['git', 'checkout', '--', 'rrr_records'], stderr=subprocess.DEVNULL)
tot = {'m': 0, 'p': 0, 'n': 0}; rep = {}
for (day, s, n, res), st in R:
    x = rep.setdefault(day, {'n': 0, 'm': [], 'p': [], 'skip': 0})
    if not st or st[0] is None: x['skip'] += 1; continue
    v = int(res); x['n'] += 1
    if v == st[0]: x['m'].append(f'{s}({v:02d})')
    if v == st[1]: x['p'].append(f'{s}({v:02d})')
for day, x in rep.items():
    print(f"{day}: checked {x['n']} sets, MegaStar {len(x['m'])} {x['m']}, PowerStar {len(x['p'])} {x['p']}, skipped {x['skip']}")
    tot['n'] += x['n']; tot['m'] += len(x['m']); tot['p'] += len(x['p'])
print(f"TOTAL: {tot['n']} set-days, MegaStar {tot['m']}, PowerStar {tot['p']}, either {tot['m'] + tot['p']} (chance {tot['n'] * 0.02:.1f})")
json.dump([[list(a), st] for a, st in R], open('spl/stars_check.json', 'w'))
