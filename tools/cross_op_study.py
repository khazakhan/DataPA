"""CROSS-OP study (user 2026-11-29): 'check EP value with ROOT operations, and ROOT value with EP operations;
if needed change the sign, add or remove cut, and inc and dec' - on NEW FINAL 4.
EP op = op prev->EP (e.g. 54->06 cut/+2); ROOT op = op EP->ROOT (06->89 -2/c-2).
  A  = EP  + ROOT op  (= the ROOT itself)         B = ROOT + EP op
  C  = EP  + EP op (same move again, control)     D = ROOT + ROOT op
Each digit op = cut flag + step (-2..2).  Variants per digit: orig, flip sign, cut toggle, step +1, step -1
-> 25 numbers per base.  Part 1: single-number hit rate of every (base, tens variant, units variant), learn 1-12 /
prove 13-24 (chance 1%).  Part 2: NEW FINAL 4 with a re-rank bonus for numbers in the chosen cross-op set."""
import sys, pickle, math, itertools
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
D = pickle.load(open(sys.argv[1], 'rb'))
def dop(a, b):
    d = (b - a) % 10
    if d in (0, 1, 2, 8, 9): return 0, (d if d <= 2 else d - 10)
    d = (b - (a + 5)) % 10; return 1, (d if d <= 2 else d - 10)
VAR = {'orig': lambda c, s: (c, s), 'flip': lambda c, s: (c, -s), 'cut±': lambda c, s: (1 - c, s),
       'inc': lambda c, s: (c, s + 1), 'dec': lambda c, s: (c, s - 1)}
def app(x, op, vt, vu):
    (ct, st), (cu, su) = op; ct, st = VAR[vt](ct, st); cu, su = VAR[vu](cu, su)
    t, u = divmod(x, 10); return 10 * ((t + 5 * ct + st) % 10) + (u + 5 * cu + su) % 10
recs = []; di = 0
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    Dk = [d for d in D if d['k'] == k]; j = 0
    for r in R:
        h = [v for v in S[:r['pos']] if v is not None]
        if len(h) < 50 or not r.get('rank_all'): continue
        d = Dk[j]; j += 1
        assert d['res'] == r['result']
        ep, prev = h[-1], h[-2]; root = None
        for i in range(len(h) - 2, -1, -1):
            if h[i] == ep: root = h[i + 1]; break
        if root is None: continue
        epop = (dop(prev // 10, ep // 10), dop(prev % 10, ep % 10)); rop = (dop(ep // 10, root // 10), dop(ep % 10, root % 10))
        base = {'A EP+ROOTop': (ep, rop), 'B ROOT+EPop': (root, epop), 'C EP+EPop': (ep, epop), 'D ROOT+ROOTop': (root, rop)}
        cand = {(b, vt, vu): app(x, op, vt, vu) for b, (x, op) in base.items() for vt in VAR for vu in VAR}
        recs.append((k, d, cand))
print(f'rounds with a ROOT: {len(recs)}', flush=True)
# Part 1: single numbers
keys = list(recs[0][2])
L = {key: [0, 0] for key in keys}; n = [0, 0]
for k, d, cand in recs:
    p = 0 if k <= 12 else 1; n[p] += 1
    for key, v in cand.items(): L[key][p] += d['res'] == v
rows = sorted(keys, key=lambda key: -L[key][0])
print('\n| Base | tens var | units var | learn % | prove % |\n|---|---|---|---|---|')
for key in rows[:15]:
    print(f'| {key[0]} | {key[1]} | {key[2]} | {100*L[key][0]/n[0]:.2f} | {100*L[key][1]/n[1]:.2f} |')
print('...worst learn:', ', '.join(f'{k_[0][:1]} {k_[1]}/{k_[2]} {100*L[k_][0]/n[0]:.2f}|{100*L[k_][1]/n[1]:.2f}' for k_ in rows[-4:]))
for b in ('A EP+ROOTop', 'B ROOT+EPop', 'C EP+EPop', 'D ROOT+ROOTop'):
    k_ = (b, 'orig', 'orig'); print(f'{b} orig/orig: learn {100*L[k_][0]/n[0]:.2f}% prove {100*L[k_][1]/n[1]:.2f}%')
# set of 25 per base: union hit rate vs size
for b in ('A EP+ROOTop', 'B ROOT+EPop'):
    hh = [0, 0]; sz = 0
    for k, d, cand in recs:
        s = {v for key, v in cand.items() if key[0] == b}; sz += len(s); hh[0 if k <= 12 else 1] += d['res'] in s
    print(f'{b} all 25 variants as a set: avg {sz/len(recs):.1f} numbers, learn {100*hh[0]/n[0]:.2f}% prove {100*hh[1]/n[1]:.2f}% (chance = size%)')
pickle.dump((L, n), open(sys.argv[1] + '.cross', 'wb'))
# Part 2: NEW FINAL 4 re-rank bonus for numbers in a cross-op set (set chosen on learn)
def f4(d, bonus, w):
    op = {x: i for i, x in enumerate(d['o'])}; cp = {x: i for i, x in enumerate(d['c'])}; pool = d['pool']
    s = sorted(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10] - w * (v in bonus), pool.index(v)))
    return [x for x in s if x != d['ep']][:3] + [d['ep']] if d['rate'] >= 0.01 else s[:4]
SETS = {'top1 key': rows[:1], 'top3 keys': rows[:3], 'top6 keys': rows[:6], 'top10 keys': rows[:10],
        'A all 25': [k_ for k_ in keys if k_[0] == 'A EP+ROOTop'], 'B all 25': [k_ for k_ in keys if k_[0] == 'B ROOT+EPop'],
        'A+B orig': [('A EP+ROOTop', 'orig', 'orig'), ('B ROOT+EPop', 'orig', 'orig')]}
print('\n| NEW F4 + bonus | w | learn | prove |\n|---|---|---|---|')
base = [0, 0]
for k, d, cand in recs: base[0 if k <= 12 else 1] += d['res'] in f4(d, set(), 0)
print(f'| live NEW FINAL 4 | 0 | {100*base[0]/n[0]:.2f}% | {100*base[1]/n[1]:.2f}% |')
best = None
for name, ks in SETS.items():
    for w in (1, 2, 4, 8):
        hh = [0, 0]
        for k, d, cand in recs:
            hh[0 if k <= 12 else 1] += d['res'] in f4(d, {cand[x] for x in ks}, w)
        print(f'| {name} | {w} | {100*hh[0]/n[0]:.2f}% | {100*hh[1]/n[1]:.2f}% |', flush=True)
        if best is None or hh[0] > best[0]: best = (hh[0], name, w, hh[1])
print(f'\nLEARN-CHOSEN: {best[1]} w={best[2]}: learn {100*best[0]/n[0]:.2f}% prove {100*best[3]/n[1]:.2f}% vs live {100*base[0]/n[0]:.2f}% / {100*base[1]/n[1]:.2f}%')
