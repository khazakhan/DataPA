"""EDRPASS (user 2026-12-04): which charts pass most often with a 40-number list, and do same-kind POOLS beat one pool for all?
Each chart: older 70% DEV (train, kind measured here), newer 30% TEST split T1/T2.  Lists = top 40 of an HGB scorer (SPL features).
A: one pool (all charts).  B: 3 pools by kind (DEV evenness x repeat rate, terciles of a combined score).  Chance = 40%.
Output spl/edrpass.json + table.  Usage: python3 tools/edrpass_test.py"""
import os, sys, glob, json, math, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.argv = ['x']
import importlib.util as u; sp = u.spec_from_file_location('m', 'tools/spl_model.py'); m = u.module_from_spec(sp); sp.loader.exec_module(m)
rng = np.random.default_rng(11); C = {}
for f in sorted(glob.glob('spl/charts/dp_*.txt')):
    seq = m.load(f)
    if len(seq) < 300: continue
    cut = 100 + int((len(seq) - 100) * 0.7); mid = cut + (len(seq) - cut) // 2; dev = seq[:cut]
    even = np.sort(np.bincount(dev, minlength=100))[-10:].sum() / cut; rep = sum(a == b for a, b in zip(dev, dev[1:])) / cut
    Xd, yd, T = [], [], []
    for t, X in m.feats(seq):
        if t >= len(seq): break
        if t < cut:
            if rng.random() < 0.25: Xd.append(X.astype(np.float32)); yd.append(np.arange(100) == seq[t])
        else: T.append((X.astype(np.float32), seq[t], t < mid))
    C[os.path.basename(f)[3:-4]] = dict(Xd=np.vstack(Xd), yd=np.concatenate(yd), T=T, kind=even * 10 + rep * 5)
    print('loaded', len(C), flush=True)
def fit(names):
    return HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=500, random_state=1).fit(
        np.vstack([C[k]['Xd'] for k in names]), np.concatenate([C[k]['yd'] for k in names]))
def score(M, names, R, tag):
    for k in names:
        h = [0, 0, 0, 0]
        for X, y, first in C[k]['T']:
            ok = y in np.argsort(-M.predict_proba(X)[:, 1])[:40]; i = 0 if first else 2; h[i] += ok; h[i + 1] += 1
        R.setdefault(k, {})[tag] = h
R = {}; allk = list(C); score(fit(allk), allk, R, 'A'); print('pool A done', flush=True)
ks = sorted(allk, key=lambda k: C[k]['kind']); groups = [ks[:len(ks) // 3], ks[len(ks) // 3:2 * len(ks) // 3], ks[2 * len(ks) // 3:]]
for g in groups: score(fit(g), g, R, 'B')
print('pools B done', flush=True)
for k in R: R[k]['kind'] = [i for i, g in enumerate(groups) if k in g][0]
json.dump(R, open('spl/edrpass.json', 'w'), indent=0)
z = lambda h, n: (h - 0.4 * n) / math.sqrt(n * 0.24)
for tag in 'AB':
    H = sum(R[k][tag][0] + R[k][tag][2] for k in R); N = sum(R[k][tag][1] + R[k][tag][3] for k in R)
    print(f'{"one pool" if tag == "A" else "3 same-kind pools"}: {100*H/N:.2f}% pass with 40 (chance 40%, z {z(H, N):+.1f}, {N} test rounds)')
for g in range(3):
    for tag in 'AB':
        H = sum(R[k][tag][0] + R[k][tag][2] for k in R if R[k]['kind'] == g); N = sum(R[k][tag][1] + R[k][tag][3] for k in R if R[k]['kind'] == g)
        print(f'  kind {g + 1} ({len(groups[g])} charts) {tag}: {100*H/N:.2f}%')
best = 'B' if sum(R[k]['B'][0] + R[k]['B'][2] for k in R) > sum(R[k]['A'][0] + R[k]['A'][2] for k in R) else 'A'
o = sorted(R, key=lambda k: -R[k][best][0] / R[k][best][1]); r = lambda k, i: R[k][best][i] / R[k][best][i + 1]
for q, grp in (('best 20 by T1', o[:20]), ('best 40 by T1', o[:40]), ('worst 40 by T1', o[-40:])):
    H = sum(R[k][best][2] for k in grp); N = sum(R[k][best][3] for k in grp); print(f'{q}: confirm on T2 {100*H/N:.2f}%')
sh = lambda h, n: (h + 4) / (n + 10)
E = sorted([k for k in R if r(k, 0) > 0.4 and r(k, 2) > 0.4], key=lambda k: -min(sh(R[k][best][0], R[k][best][1]), sh(R[k][best][2], R[k][best][3])))
print('EDRPASS charts (beat 40% in both halves, ranked by weaker half):')
for i, k in enumerate(E[:40], 1): print(f'{i:2} {k:26} T1 {R[k][best][0]}/{R[k][best][1]}  T2 {R[k][best][2]}/{R[k][best][3]}  = {100*(R[k][best][0]+R[k][best][2])/(R[k][best][1]+R[k][best][3]):.1f}%')
json.dump(dict(best=best, edrpass=E[:40]), open('spl/edrpass_list.json', 'w'))
