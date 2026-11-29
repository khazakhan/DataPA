"""ROCKET BOOST test (user 2026-11-29: 'if we implement sharp pick four - how much rocket speed per last day
across the whole sets; if it gives improvement build it as rocket boost, check it beats NEW FINAL 4, then
implement').  SHARP 4 = four numbers taken from the single-number methods of tools/sharp2_study.py.
Build order is chosen on Sets 1-12 only (greedy: each step adds the method that gains most hits), then
proved on Sets 13-24 against NEW FINAL 4 (paired z), plus last day (last result of each set) and last block
(last 7 results of each set).  Usage: python3 tools/rocket_study.py <f4deep.pkl>"""
import sys, pickle, math
D = pickle.load(open(sys.argv[1], 'rb'))
def cands(d):
    op = {x: i for i, x in enumerate(d['o'])}; cp = {x: i for i, x in enumerate(d['c'])}; pool = d['pool']
    s = sorted(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v)))
    f4 = [x for x in s if x != d['ep']][:3] + [d['ep']] if d['rate'] >= 0.01 else s[:4]
    F = dict(zip(pool, d['f']))
    best = lambda j, sgn=1, among=pool: max(among, key=lambda v: (sgn * F[v][j], -pool.index(v)))
    C = {'SHARP PICK': d['ep'] if d['rate'] >= 0.01 else f4[0], 'EP': d['ep'], 'F4 #1': f4[0], 'F4 #2': f4[1],
         'F4 #3': f4[2], 'F4 slot4': f4[3], 'vote #1': pool[0], 'vote #2': pool[1],
         'OC best': min(pool, key=lambda v: (op[v // 10] + cp[v % 10], pool.index(v))),
         're-rank #5': s[4] if s[4] not in f4 else s[5], 'top EP follower': best(3), 'top ROOT follower': best(4),
         'hot 30': best(1), 'hot 100': best(2), 'shortest gap': best(0, -1), 'family-strong': best(6)}
    return C, f4
R = []
for d in D:
    C, f4 = cands(d); R.append((d['k'], d['res'], C, f4))
last1 = {}; last7 = {}
for i, r in enumerate(R):
    last1[r[0]] = i
idx_by_k = {}
for i, r in enumerate(R): idx_by_k.setdefault(r[0], []).append(i)
LD = {last1[k] for k in last1}; LB = {i for k in idx_by_k for i in idx_by_k[k][-7:]}
names = list(R[0][2])
def build(order, C):
    out = []
    for n in order:
        if C[n] not in out: out.append(C[n])
        if len(out) == 4: break
    return out
# greedy order on learn
order = []
learn = [r for r in R if r[0] <= 12]
while len(order) < 8:
    bestn, bh = None, -1
    for n in names:
        if n in order: continue
        h = sum(r[1] in build(order + [n], r[2]) for r in learn)
        if h > bh: bestn, bh = n, h
    order.append(bestn)
print('Greedy order chosen on Sets 1-12:', ' > '.join(order))
rules = {'NEW FINAL 4 (live)': lambda r: r[3], 'SHARP 4 (greedy, learn-chosen)': lambda r: build(order, r[2]),
         'SHARP 4 = SHARP PICK + F4 #1-3': lambda r: build(['SHARP PICK', 'F4 #1', 'F4 #2', 'F4 #3', 'F4 slot4'], r[2]),
         'SHARP 4 = SHARP PICK + OC best + F4 #1-2': lambda r: build(['SHARP PICK', 'OC best', 'F4 #1', 'F4 #2', 'F4 #3'], r[2]),
         'SHARP 4 = EP + F4 #1-3 always': lambda r: build(['EP', 'F4 #1', 'F4 #2', 'F4 #3'], r[2])}
print('\n| Rule | Sets 1-12 | Sets 13-24 | last day (24) | last block (168) | prove paired vs NEW F4 |\n|---|---|---|---|---|---|')
for nm, f in rules.items():
    hl = nl = hp = np_ = ld = lb = w = l = 0
    for i, r in enumerate(R):
        a = r[1] in f(r); b = r[1] in r[3]
        if r[0] <= 12: hl += a; nl += 1
        else: hp += a; np_ += 1; w += a and not b; l += b and not a
        ld += a and i in LD; lb += a and i in LB
    z = (w - l) / math.sqrt(max(w + l, 1))
    print(f'| {nm} | {100*hl/nl:.2f}% | {100*hp/np_:.2f}% | {ld} | {lb} | +{w} / -{l}, z = {z:.2f} |')
print('\nchance: 4 numbers = 4%; last day 24 rounds -> 0.96 expected; last block 168 -> 6.7')
