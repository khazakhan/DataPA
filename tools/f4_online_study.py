"""NEW FINAL 4: (a) per-chart online switch between rules by their hits in that chart's last N rounds,
(b) rule-vote ensemble.  Walk-forward (only past rounds of the same set are used).  Learn 1-12 / prove 13-24."""
import sys, pickle, math
D = pickle.load(open(sys.argv[1], 'rb'))
def mk(wv, wo, wc, N=40):
    def f(d):
        op = {x: i for i, x in enumerate(d['o'])}; cp = {x: i for i, x in enumerate(d['c'])}; pool = d['pool'][:N]
        s = sorted(pool, key=lambda v: (wv * pool.index(v) / max(N - 1, 1) * 10 + wo * op[v // 10] + wc * cp[v % 10], pool.index(v)))
        return s
    return f
RULES = {'live v1o2c2': mk(1, 2, 2), 'vote only': mk(1, 0, 0), 'v1o3c3': mk(1, 3, 3), 'v1o2c0': mk(1, 2, 0),
         'v1o0c2': mk(1, 0, 2), 'v2o2c2 top20': mk(2, 2, 2, 20), 'v1o4c4': mk(1, 4, 4)}
def f4of(order, d):
    if d['rate'] >= 0.01: return [x for x in order if x != d['ep']][:3] + [d['ep']]
    return order[:4]
for d in D: d['ord'] = {n: f(d) for n, f in RULES.items()}
def run(mode, N=100):
    res = {}
    hist = {}
    for d in D:
        k = d['k']; H = hist.setdefault(k, {n: [] for n in RULES})
        if mode in RULES: f4 = f4of(d['ord'][mode], d)
        elif mode == 'switch':
            sc = {n: sum(H[n][-N:]) for n in RULES}; bestn = max(RULES, key=lambda n: (sc[n], n == 'live v1o2c2'))
            f4 = f4of(d['ord'][bestn], d)
        elif mode == 'ensemble':
            cnt = {}
            for n in RULES:
                for i, v in enumerate(d['ord'][n][:8]): cnt[v] = cnt.get(v, 0) + (8 - i)
            order = sorted(cnt, key=lambda v: (-cnt[v], d['ord']['live v1o2c2'].index(v) if v in d['ord']['live v1o2c2'] else 99))
            f4 = f4of(order, d)
        for n in RULES: H[n].append(d['res'] in f4of(d['ord'][n], d))
        part = 'L' if k <= 12 else 'P'; x = res.setdefault(part, [0, 0]); x[0] += d['res'] in f4; x[1] += 1
    return res
for m in list(RULES) + ['switch', 'ensemble']:
    r = run(m); print(f"{m:14s} learn {r['L'][0]} ({100*r['L'][0]/r['L'][1]:.2f}%)  prove {r['P'][0]} ({100*r['P'][0]/r['P'][1]:.2f}%)", flush=True)
for N in (50, 200, 400):
    r = run('switch', N); print(f"switch N={N:<4d} learn {r['L'][0]} ({100*r['L'][0]/r['L'][1]:.2f}%)  prove {r['P'][0]} ({100*r['P'][0]/r['P'][1]:.2f}%)", flush=True)
