"""🏆 SUPREME 10 (user 2026-11-29 'target 12/24 sets pass, size 10, best of best supreme method, use your IT
knowledge and implement').  Gradient-boosted trees (sklearn HistGradientBoosting) score all 100 numbers from
the chart history, the vote 40, the FINAL 2 OPEN / CLOSE orders and the repeat rate; the 10 best scores =
SUPREME 10; the 20 best = 👑 SUPREME-KING-20 (block target, user 2026-11-29).  feats() is shared by the study (tools/supreme10_build.py / supreme10_study.py) and the live page,
so the live numbers come from exactly the tested code.  Model file: tools/supreme10_model.pkl (trained on all
24 sets by tools/supreme10_study.py --save)."""
import os, pickle, numpy as np
V = np.arange(100); T = V // 10; U = V % 10
NAMES = ['vote place', 're-rank place', 'in NEW FINAL 4', 'in OPEN2xCLOSE5', 'OPEN place', 'CLOSE place', 'gap',
         'count 10', 'count 30', 'count 100', 'count 300', 'EP follower', 'ROOT follower', 'tens op EP', 'units op EP',
         'tens op ROOT', 'units op ROOT', 'is EP', 'is ROOT', 'EP reverse', 'EP full cut', 'repeat rate', 'double']
def rerank(pool, o, c):
    op = {x: j for j, x in enumerate(o)}; cp = {x: j for j, x in enumerate(c)}
    return sorted(pool, key=lambda v: (pool.index(v) / 39 * 10 + 2 * op[v // 10] + 2 * cp[v % 10], pool.index(v)))
def feats(h, pool, o, c, rate):
    h = [v for v in h if v is not None]; a = np.array(h); L = len(a); ep = h[-1]
    s = rerank(pool, o, c); f4 = [x for x in s if x != ep][:3] + [ep] if rate >= 0.01 else s[:4]
    op = {x: j for j, x in enumerate(o)}; cp = {x: j for j, x in enumerate(c)}
    grid = [t * 10 + u for t in o[:2] for u in c[:5]]
    vp = np.full(100, 40); vp[pool] = np.arange(len(pool)); rp = np.full(100, 40); rp[s] = np.arange(len(s))
    last = np.full(100, -1); last[a] = np.arange(L); gap = np.where(last >= 0, L - 1 - last, 999)
    cnt = [np.bincount(a[-w:], minlength=100) for w in (10, 30, 100, 300)]
    fol = np.bincount(a[1:][a[:-1] == ep], minlength=100)
    idx = np.where(a[:-1] == ep)[0]; root = int(a[idx[-2] + 1]) if len(idx) >= 2 else ep
    folr = np.bincount(a[1:][a[:-1] == root], minlength=100)
    et, eu, rt, ru = ep // 10, ep % 10, root // 10, root % 10
    return np.column_stack([vp, rp, np.isin(V, f4), np.isin(V, grid), [op[t] for t in T], [cp[u] for u in U], gap, *cnt,
                            fol, folr, (T - et) % 10, (U - eu) % 10, (T - rt) % 10, (U - ru) % 10, V == ep, V == root,
                            V == eu * 10 + et, V == (et + 5) % 10 * 10 + (eu + 5) % 10, np.full(100, rate), T == U]).astype(np.float32)
_M = None
def top10(h, pool, o, c, rate, n=10):
    global _M
    if _M is None:
        _M = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'supreme10_model.pkl'), 'rb'))
    p = _M.predict_proba(feats(h, pool, o, c, rate))[:, 1]
    return [int(v) for v in np.argsort(-p, kind='stable')[:n]]
