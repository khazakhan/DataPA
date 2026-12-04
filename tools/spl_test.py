"""SPL (Single Prediction Logic) walk-forward test on all downloaded dpbossss charts.
Every rule picks ONE number for the next result from earlier results only.  Each chart: rounds from the 100th result on;
older 70% = DEV (choose), newer 30% = TEST (confirm).  Chance = 1%.  Usage: python3 tools/spl_test.py"""
import os, glob, math, json, numpy as np
from collections import deque
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WIN = (10, 20, 30, 50, 100, 200, 500)
def load(f):
    v = [x.split()[-1] for x in open(f).read().split('\n') if x.strip()]
    return [int(x) for x in v if x.isdigit()]
REV = np.array([v % 10 * 10 + v // 10 for v in range(100)]); CUT = np.array([(v // 10 + 5) % 10 * 10 + (v % 10 + 5) % 10 for v in range(100)])
def picks(h_len_state):
    pass
def run_chart(seq):
    """yield (t, {rule: pick}) for t >= 100"""
    n = len(seq); tot = np.zeros(100); last = np.full(100, -1.0); win = {w: np.zeros(100) for w in WIN}
    tr = np.zeros((100, 100)); od = {w: np.zeros(10) for w in (20, 100)}; cd = {w: np.zeros(10) for w in (20, 100)}; odt = np.zeros(10); cdt = np.zeros(10)
    for t in range(n):
        if t >= 100:
            e = seq[t - 1]; rec = last / (t + 1)                       # recency tie-break in [0,1)
            P = {'REPEAT': e, 'REVERSE': int(REV[e]), 'CUT': int(CUT[e]), 'CUT_REV': int(REV[CUT[e]]),
                 'FREQ_ALL': int(np.argmax(tot + rec)), 'DUE': int(np.argmin(last)), 'FOLLOWER': int(np.argmax(tr[e] * 10 + tot / (t + 1) + rec * 1e-3)),
                 'FOLLOWER_REV': int(REV[np.argmax(tr[e] * 10 + tot / (t + 1) + rec * 1e-3)]),
                 'OPENxCLOSE_ALL': int(np.argmax(odt)) * 10 + int(np.argmax(cdt))}
            for w in WIN: P[f'FREQ_{w}'] = int(np.argmax(win[w] + rec))
            for w in (20, 100): P[f'OPENxCLOSE_{w}'] = int(np.argmax(od[w] + odt / 1e4)) * 10 + int(np.argmax(cd[w] + cdt / 1e4))
            yield t, P
        v = seq[t]; tot[v] += 1; last[v] = t
        if t: tr[seq[t - 1], v] += 1
        odt[v // 10] += 1; cdt[v % 10] += 1
        for w in WIN:
            win[w][v] += 1
            if t - w >= 0: win[w][seq[t - w]] -= 1
        for w in (20, 100):
            od[w][v // 10] += 1; cd[w][v % 10] += 1
            if t - w >= 0: od[w][seq[t - w] // 10] -= 1; cd[w][seq[t - w] % 10] -= 1
charts = sorted(glob.glob('spl/charts/dp_*.txt')); S = {}; per = {}
for f in charts:
    seq = load(f)
    if len(seq) < 300: continue
    name = os.path.basename(f)[3:-4]; m = len(seq) - 100; cut = 100 + int(m * 0.7); per[name] = {}
    for t, P in run_chart(seq):
        part = 'dev' if t < cut else 'test'
        for r, p in P.items():
            a = S.setdefault(r, {'dev': [0, 0], 'test': [0, 0]})[part]; a[0] += p == seq[t]; a[1] += 1
            b = per[name].setdefault(r, {'dev': [0, 0], 'test': [0, 0]})[part]; b[0] += p == seq[t]; b[1] += 1
z = lambda h, n: (h - 0.01 * n) / math.sqrt(n * 0.01 * 0.99)
print(f'{len(per)} charts used')
print(f"{'rule':16} {'DEV hit%':>9} {'z':>6}  {'TEST hit%':>9} {'z':>6}  rounds dev/test")
for r, a in sorted(S.items(), key=lambda x: -x[1]['dev'][0] / x[1]['dev'][1]):
    d, te = a['dev'], a['test']; print(f"{r:16} {100*d[0]/d[1]:9.3f} {z(*d):6.1f}  {100*te[0]/te[1]:9.3f} {z(*te):6.1f}  {d[1]}/{te[1]}")
# per-chart choice: each chart uses the rule that was best on ITS dev part
h = n = 0
for name, R in per.items():
    best = max(R, key=lambda r: R[r]['dev'][0] / max(1, R[r]['dev'][1])); h += R[best]['test'][0]; n += R[best]['test'][1]
print(f"{'PER_CHART_BEST':16} {'':9} {'':6}  {100*h/n:9.3f} {z(h, n):6.1f}  -/{n}")
json.dump({'rules': S, 'per_chart': per}, open('spl/test_rules.json', 'w'))
