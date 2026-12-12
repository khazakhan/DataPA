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
# ---- SUPREME-40 new operation features (user 2026-11-29/30 deep dive 'find the gaps in supreme-40 ...
# find the cause and operations'); tools/sup40_gap_allfolds.py: 4 folds of the 24 sets, each unseen,
# 43.47% -> 44.41% (z +4.13, all 4 folds up), 10.57 -> 10.81 sets a day.  Only SUPREME-40 uses them
# (SUPREME 10 mixed on Sets 13-24, so SUPREME 10 / KING-20 keep the 23-feature model).
ENAMES = ['opf all', 'opf 300', 'opf 100', 'tens opf 300', 'units opf 300', 'lag2 opf 300', 'lag2 follower',
          'col count 20', 'col tens 20', 'col units 20', 'col opf 300', 'tens gap', 'units gap', 'tens cnt 30',
          'units cnt 30', 'family cnt 30', 'family cnt 100']
_fam = {}
for _v in V:
    _t, _u = _v // 10, _v % 10
    _m = {a * 10 + b for a in (_t, (_t + 5) % 10) for b in (_u, (_u + 5) % 10)}; _m |= {(x % 10) * 10 + x // 10 for x in _m}
    _fam[_v] = min(_m)
FAM = np.array([_fam[v] for v in V])
def _code(a, b): return ((b // 10 - a // 10) % 10) * 10 + (b % 10 - a % 10) % 10
def efeats(S, pos):
    """S = chart cells in order WITH blanks as None (7 per row), pos = index of the cell being predicted."""
    h = np.array([v for v in S[:pos] if v is not None]); L = len(h); ep = h[-1]
    c1 = _code(h[:-1], h[1:]); cv = _code(np.full(100, ep), V)
    f_all = np.bincount(c1, minlength=100) / max(1, len(c1)); f300 = np.bincount(c1[-300:], minlength=100) / max(1, len(c1[-300:]))
    f100 = np.bincount(c1[-100:], minlength=100) / max(1, len(c1[-100:]))
    tt = np.bincount(c1[-300:] // 10, minlength=10) / max(1, len(c1[-300:])); uu = np.bincount(c1[-300:] % 10, minlength=10) / max(1, len(c1[-300:]))
    c2 = _code(h[:-2], h[2:]); f2 = np.bincount(c2[-300:], minlength=100) / max(1, len(c2[-300:])); cv2 = _code(np.full(100, h[-2]), V)
    fol2 = np.bincount(h[2:][h[:-2] == h[-2]], minlength=100)
    col = [S[pos - 7 * k] for k in range(1, 21) if pos - 7 * k >= 0 and S[pos - 7 * k] is not None]; col = np.array(col, int)
    cc = np.bincount(col, minlength=100); ct = np.bincount(col // 10, minlength=10); cu = np.bincount(col % 10, minlength=10)
    raw = np.array([-1 if x is None else x for x in S[:pos]]); a7, b7 = raw[:-7], raw[7:]; ok = (a7 >= 0) & (b7 >= 0)
    c7 = _code(a7[ok], b7[ok])[-300:]; f7 = np.bincount(c7, minlength=100) / max(1, len(c7))
    up = S[pos - 7] if pos >= 7 and S[pos - 7] is not None else ep; cv7 = _code(np.full(100, up), V)
    lt = np.full(10, -1); lt[h // 10] = np.arange(L); lu = np.full(10, -1); lu[h % 10] = np.arange(L)
    gt = np.where(lt >= 0, L - 1 - lt, 999); gu = np.where(lu >= 0, L - 1 - lu, 999)
    t30 = np.bincount(h[-30:] // 10, minlength=10); u30 = np.bincount(h[-30:] % 10, minlength=10)
    fm30 = np.bincount(FAM[h[-30:]], minlength=100); fm100 = np.bincount(FAM[h[-100:]], minlength=100)
    return np.column_stack([f_all[cv], f300[cv], f100[cv], tt[cv // 10], uu[cv % 10], f2[cv2], fol2, cc, ct[T], cu[U],
                            f7[cv7], gt[T], gu[U], t30[T], u30[U], fm30[FAM], fm100[FAM]]).astype(np.float32)
_M40 = None
def top40(raw, pool, o, c, rate, n=40):
    """🏆 SUPREME-40 live: raw = chart cells with blanks as None; trailing blanks after the last result are dropped."""
    global _M40
    raw = list(raw)
    while raw and raw[-1] is None:
        raw.pop()
    if _M40 is None:
        _M40 = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'supreme40_model.pkl'), 'rb'))
    h = [v for v in raw if v is not None]
    F = np.hstack([feats(h, pool, o, c, rate), efeats(raw, len(raw))])
    if isinstance(_M40, dict) and _M40.get('deep'):   # 2026-12-13 DEEP team: + efeats2 + efeats3 (tools/sup40_deep_test.py, z +3.16)
        F = np.hstack([F, efeats2(raw, len(raw)), efeats3(raw, len(raw))])
    if isinstance(_M40, dict):   # 2026-11-30: slow-learn A + bag-3 C average (tools/sup40_angles.py, prove z +2.31)
        p = (_M40['A'].predict_proba(F)[:, 1] / _M40['ma'] +
             np.mean([m.predict_proba(F)[:, 1] for m in _M40['C']], 0) / _M40['mc'])
    else:
        p = _M40.predict_proba(F)[:, 1]
    return [int(v) for v in np.argsort(-p, kind='stable')[:n]]
_M = None
def top10(h, pool, o, c, rate, n=10):
    global _M
    if _M is None:
        _M = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'supreme10_model.pkl'), 'rb'))
    p = _M.predict_proba(feats(h, pool, o, c, rate))[:, 1]
    return [int(v) for v in np.argsort(-p, kind='stable')[:n]]

# ---- SUPREME-40 booster study 2 (user 2026-11-30 'find the new ways to make more booster @ supreme 40'):
# number identity, digit Markov chains (1 and 2 back), op context (next op after the same last op), weekday column.
E2NAMES = ['number', 'tens', 'units', 'column', 'tens|EP tens all', 'tens|EP tens 300', 'units|EP units all',
           'units|EP units 300', 'tens|2 back', 'units|2 back', 'op after same op all', 'op after same op 300',
           'column tens 300', 'column units 300']
def efeats2(S, pos):
    h = np.array([v for v in S[:pos] if v is not None]); ep, e2 = h[-1], h[-2]
    a, b = h[:-1], h[1:]
    def cond(prev, nxt, key, n=None):
        m = prev == key
        x = nxt[m] if n is None else nxt[-n:][prev[-n:] == key]
        return np.bincount(x, minlength=10) / max(1, len(x))
    tA, t3 = cond(a // 10, b // 10, ep // 10), cond(a // 10, b // 10, ep // 10, 300)
    uA, u3 = cond(a % 10, b % 10, ep % 10), cond(a % 10, b % 10, ep % 10, 300)
    m2 = (h[:-2] // 10 == e2 // 10) & (h[1:-1] // 10 == ep // 10); t2 = np.bincount(h[2:][m2] // 10, minlength=10) / max(1, m2.sum())
    m2u = (h[:-2] % 10 == e2 % 10) & (h[1:-1] % 10 == ep % 10); u2 = np.bincount(h[2:][m2u] % 10, minlength=10) / max(1, m2u.sum())
    c = _code(h[:-1], h[1:]); last = _code(e2, ep); cv = _code(np.full(100, ep), V)
    nxt = c[1:][c[:-1] == last]; oA = np.bincount(nxt, minlength=100) / max(1, len(nxt))
    nx3 = c[1:][-300:][c[:-1][-300:] == last]; o3 = np.bincount(nx3, minlength=100) / max(1, len(nx3))
    col = pos % 7
    cv_ = [S[i] for i in range(col, pos, 7) if S[i] is not None][-300:]; cv_ = np.array(cv_ if cv_ else [0], int)
    ct = np.bincount(cv_ // 10, minlength=10) / len(cv_); cu = np.bincount(cv_ % 10, minlength=10) / len(cv_)
    return np.column_stack([V, T, U, np.full(100, col), tA[T], t3[T], uA[U], u3[U], t2[T], u2[U], oA[cv], o3[cv],
                            ct[T], cu[U]]).astype(np.float32)

# ---- SUPREME-40 chart profile (2026-11-30, from tools/randomness_tests.py: 8 sets avoid repeating tens / units,
# 7 sets look like pure chance).  Per round, from the history only: tens / units repeat rate (all, last 300),
# high/low alternation rate, tens / units unevenness (chi-square, last 300) + per number: same tens / units as EP.
E3NAMES = ['tens repeat all', 'tens repeat 300', 'units repeat all', 'units repeat 300', 'high-low switch 300',
           'tens uneven 300', 'units uneven 300', 'same tens as EP', 'same units as EP']
def efeats3(S, pos):
    h = np.array([v for v in S[:pos] if v is not None]); ep = h[-1]; t, u = h // 10, h % 10; w = h[-301:]
    tr = (t[1:] == t[:-1]).mean(); ur = (u[1:] == u[:-1]).mean()
    tr3 = (w[1:] // 10 == w[:-1] // 10).mean(); ur3 = (w[1:] % 10 == w[:-1] % 10).mean()
    hl = ((w[1:] > 49) != (w[:-1] > 49)).mean()
    ct = np.bincount(w // 10, minlength=10); cu = np.bincount(w % 10, minlength=10); e = len(w) / 10
    xt = ((ct - e) ** 2 / e).sum(); xu = ((cu - e) ** 2 / e).sum()
    return np.column_stack([np.full((100, 7), [tr, tr3, ur, ur3, hl, xt, xu]), T == ep // 10, U == ep % 10]).astype(np.float32)
