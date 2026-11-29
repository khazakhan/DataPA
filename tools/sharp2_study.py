"""SHARP PICK upgrade search (user 2026-11-29 'by using all the methods and rules implement a sharp pick for
new final 4, improvise strong pick').  One number per round.  Candidates come from every method on the
feature cache (NEW FINAL 4 slots, vote #1, EP, top EP follower, top ROOT follower, hottest in last 30/100,
shortest gap, STRONG 20 inside F4, family-strong).  The chart's repeat rate is split into bands; on Sets 1-12
the best candidate per band is chosen, then proved on Sets 13-24 against the live SHARP PICK (paired z).
Usage: python3 tools/sharp2_study.py <f4deep.pkl>"""
import sys, pickle, math
D = pickle.load(open(sys.argv[1], 'rb'))
BANDS = [(0, .005), (.005, .01), (.01, .015), (.015, .02), (.02, .03), (.03, 9)]
def band(r): return next(i for i, (a, b) in enumerate(BANDS) if a <= r < b)
def cands(d):
    op = {x: i for i, x in enumerate(d['o'])}; cp = {x: i for i, x in enumerate(d['c'])}; pool = d['pool']
    s = sorted(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v)))
    f4 = [x for x in s if x != d['ep']][:3] + [d['ep']] if d['rate'] >= 0.01 else s[:4]
    F = dict(zip(pool, d['f']))
    best = lambda j, sgn=1, among=pool: max(among, key=lambda v: (sgn * F[v][j], -pool.index(v)))
    C = {'LIVE SHARP': d['ep'] if d['rate'] >= 0.01 else f4[0], 'EP': d['ep'],
         'F4 #1': f4[0], 'F4 #2': f4[1], 'F4 #3': f4[2], 'F4 slot4': f4[3], 'vote #1': pool[0],
         'OC best (open1 x close1)': min(pool, key=lambda v: (op[v // 10] + cp[v % 10], pool.index(v))),
         'top EP follower': best(3), 'top ROOT follower': best(4), 'hot 30': best(1), 'hot 100': best(2),
         'shortest gap': best(0, -1), 'family-strong': best(6),
         'F4 top EP follower': best(3, 1, f4[:3]), 'F4 hot 30': best(1, 1, f4[:3]), 'F4 hot 100': best(2, 1, f4[:3]),
         'F4 family-strong': best(6, 1, f4[:3]), 'F4 STRONG20': next((v for v in f4[:3] if F[v][5]), f4[0]),
         'F4 longest gap': best(0, 1, f4[:3]), 'F4 shortest gap': best(0, -1, f4[:3])}
    return C
rows = [(d['k'], band(d['rate']), d['res'], cands(d)) for d in D]
names = list(rows[0][3])
T = {}  # (half, band, name) -> hits ; n
N = {}
for k, b, res, C in rows:
    h = 0 if k <= 12 else 1; N[h, b] = N.get((h, b), 0) + 1
    for n, v in C.items(): T[h, b, n] = T.get((h, b, n), 0) + (v == res)
out = []
P = lambda x: f'{100*x:.2f}%'
out.append('| Repeat band | rounds L/P | best on Sets 1-12 | its learn | its prove | live SHARP learn | live SHARP prove |\n|---|---|---|---|---|---|---|')
choice = {}
for b, (lo, hi) in enumerate(BANDS):
    nl, np_ = N.get((0, b), 1), N.get((1, b), 1)
    bn = max(names, key=lambda n: (T.get((0, b, n), 0), n == 'LIVE SHARP'))
    choice[b] = bn
    out.append(f"| {100*lo:.1f}-{min(100*hi,99):.1f}% | {nl}/{np_} | {bn} | {P(T.get((0,b,bn),0)/nl)} | {P(T.get((1,b,bn),0)/np_)} | {P(T.get((0,b,'LIVE SHARP'),0)/nl)} | {P(T.get((1,b,'LIVE SHARP'),0)/np_)} |")
out.append('\n| Single method, every round | Sets 1-12 | Sets 13-24 | all 24 |\n|---|---|---|---|')
for n in sorted(names, key=lambda n: -sum(T.get((h, b, n), 0) for h in (0, 1) for b in range(len(BANDS)))):
    l = sum(T.get((0, b, n), 0) for b in range(len(BANDS))); p = sum(T.get((1, b, n), 0) for b in range(len(BANDS)))
    nl = sum(N.get((0, b), 0) for b in range(len(BANDS))); np_ = sum(N.get((1, b), 0) for b in range(len(BANDS)))
    out.append(f'| {n} | {P(l/nl)} | {P(p/np_)} | {P((l+p)/(nl+np_))} |')
w = l_ = 0; hl = hp = 0; nl = np_ = 0
for k, b, res, C in rows:
    v = C[choice[b]]; a = v == res; c = C['LIVE SHARP'] == res
    if k <= 12: hl += a; nl += 1
    else: hp += a; np_ += 1; w += a and not c; l_ += c and not a
out.append(f'\nBAND-CHOSEN rule: learn {P(hl/nl)}, prove {P(hp/np_)}; prove paired vs live SHARP: new-only {w}, live-only {l_}, z = {(w-l_)/math.sqrt(max(w+l_,1)):.2f}')
print('\n'.join(out))
