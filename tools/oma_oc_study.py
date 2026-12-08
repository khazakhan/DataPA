"""ONE MEN ARMY OPEN/CLOSE study (user 2026-12-08): ONE OPEN digit (tens) + ONE CLOSE digit (units) per chart,
for every chart of every site we read (spl/charts: dpbossss, lottoluck, tara567, dpboss220patti, mangalgames).
Fair test: the last K results of each chart are held out; the pooled digit model is trained only on earlier results.
Methods compared per side: freq-all, freq-30, step (last digit -> next), robust (step + step-after-step), model (HGB).
Then 'best of best charts': charts are ranked on the OLDER half of the held-out rounds and judged on the NEWER half.
Chance: OPEN 10%, CLOSE 10%, at least one of the two 19%, both 1%.
Usage: python3 tools/oma_oc_study.py [K=150]   -> spl/oma_oc_study.json + spl/oma_oc_study.md"""
import os, sys, json, glob, pickle, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from spl_model import load
from sklearn.ensemble import HistGradientBoostingClassifier
K = int(sys.argv[1]) if __name__ == "__main__" and len(sys.argv) > 1 else 150
MINLEN = 400

def side_feats(d, o, start=60):
    """d = digit sequence of this side, o = other side's digits. yields (t, F[10, nf]) built from d[:t], o[:t]."""
    n = len(d); tot = np.zeros(10); tr = np.ones((10, 10)); st2 = np.ones((10, 10)); last = np.full(10, -1.0)
    for t in range(n + 1):
        if t >= start:
            a = np.array(d[:t]); L = d[t - 1]; s1 = (d[t - 1] - d[t - 2]) % 10
            f = np.zeros((10, 16))
            for j, w in enumerate((10, 30, 100)):
                f[:, j] = np.bincount(a[-w:], minlength=10) / w
            f[:, 3] = tot / t
            f[:, 4] = np.minimum(t - 1 - last, 60)
            f[:, 5] = tr[L] / tr[L].sum()
            stp = st2[s1] / st2[s1].sum(); f[:, 6] = np.roll(stp, L)          # next digit = L + step
            f[:, 7] = (np.arange(10) == L); f[:, 8] = (np.arange(10) == (L + 5) % 10)
            f[:, 9] = (np.arange(10) == o[t - 1]); f[:, 10] = (np.arange(10) == (o[t - 1] + 5) % 10)
            f[:, 11] = (np.arange(10) == d[t - 2])
            f[:, 12] = np.bincount(np.array(o[max(0, t - 30):t]), minlength=10) / min(30, t)
            f[:, 13] = np.argsort(np.argsort(-f[:, 3]))   # rank all-time
            f[:, 14] = np.argsort(np.argsort(-f[:, 1]))
            f[:, 15] = np.argsort(np.argsort(-f[:, 5]))
            yield t, f
        if t == n: break
        x = d[t]; tot[x] += 1; last[x] = t
        if t >= 1: tr[d[t - 1], x] += 1
        if t >= 2: st2[(d[t - 1] - d[t - 2]) % 10, (x - d[t - 1]) % 10] += 1

def charts():
    """charts with >= MINLEN results; a chart copied on two sites (>30% shared 7-result runs) is kept once (the longer)."""
    S = {os.path.basename(f)[:-4]: load(f) for f in sorted(glob.glob('spl/charts/*.txt'))}
    S = {c: s for c, s in S.items() if len(s) >= MINLEN}
    G = {c: set(tuple(s[-200:][i:i + 7]) for i in range(193)) for c, s in S.items()}
    out = {}
    for c in sorted(S, key=lambda c: -len(S[c])):
        if any(len(G[c] & G[k]) > 0.3 * len(G[c]) for k in out): continue
        out[c] = S[c]
    return out

def pick(f, meth, m=None):
    if meth == 'freq': return int(np.argmax(f[:, 3]))
    if meth == 'freq30': return int(np.argmax(f[:, 1] + 1e-3 * f[:, 3]))
    if meth == 'step': return int(np.argmax(f[:, 5]))
    if meth == 'robust': return int(np.argmax(np.argsort(np.argsort(f[:, 5])) + np.argsort(np.argsort(f[:, 6]))))
    return int(np.argmax(m.predict_proba(f)[:, 1]))

if __name__ == '__main__':
    C = charts(); print(len(C), 'charts (>=', MINLEN, 'results, duplicates removed)', flush=True)
    data = {}
    for c, s in C.items():
        T = [v // 10 for v in s]; U = [v % 10 for v in s]
        data[c] = {'open': (T, U), 'close': (U, T)}
    models = {}; R = {}
    for side in ('open', 'close'):
        X, y = [], []
        for c in C:
            d, o = data[c][side]; n = len(d)
            for t, f in side_feats(d, o):
                if t >= n - K: break
                if t % 2: continue
                X.append(f); y.append(np.arange(10) == d[t])
        X = np.concatenate(X); y = np.concatenate(y)
        print(side, 'train rows', len(y), flush=True)
        models[side] = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=400).fit(X, y)
        for c in C:
            d, o = data[c][side]; n = len(d); hits = {k: [] for k in ('freq', 'freq30', 'step', 'robust', 'model')}
            for t, f in side_feats(d, o, start=n - K):
                if t == n: break
                for k in hits: hits[k].append(int(pick(f, k, models[side]) == d[t]))
            R.setdefault(c, {})[side] = hits
        print(side, {k: round(100 * np.mean([R[c][side][k] for c in C]), 2) for k in ('freq', 'freq30', 'step', 'robust', 'model')}, flush=True)
    pickle.dump(models, open('spl/oma_oc_model_test.pkl', 'wb'))
    json.dump(R, open('spl/oma_oc_study.json', 'w'))
