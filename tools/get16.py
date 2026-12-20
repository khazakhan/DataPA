"""ROBUST GET16 + BULLET (user 2026-12-11): 16 numbers per set from ALL our lists, each number marked by how many of 10
lists hold it (SUPREME-40, its 4 team models, VOTE 40, FFF-30, FFF-40, MOST-FREQUENT-40, RECENT-40).
Rule (tools/get16_study.py, spl/get16_study.md): score = -SUPREME rank + 2 x list votes, top 16; BULLET = the top one.
Chosen on older rounds only; LAST YEAR (7,200 rounds never used to choose): GET16 19.74% (plain SUPREME 16 19.36%,
chance 16%), held on Sets 01-12 (20.08%) and 13-24 (19.39%); BULLET about 1.35% (chance 1%).  Never sure hits.
get16(raw, inp, rank100) -> (16 numbers best first, votes dict)."""
import os, sys, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from supreme10 import feats, efeats, efeats2, efeats3
_M = None
def _rank(p): return np.argsort(np.argsort(-p, kind='stable'), kind='stable')
def get16(raw, inp, rank100):
    global _M
    raw = list(raw)
    while raw and raw[-1] is None: raw.pop()
    if _M is None: _M = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'supreme40_model.pkl'), 'rb'))
    h = [v for v in raw if v is not None]; pool, o, c, rate = inp['pool'], inp['open'], inp['close'], inp['rate']
    F = np.hstack([feats(h, pool, o, c, rate), efeats(raw, len(raw))])
    if _M.get('deep'): F = np.hstack([F, efeats2(raw, len(raw)), efeats3(raw, len(raw))])   # 2026-12-13 DEEP SUPREME-40 team (63 features)
    team = [_rank(m.predict_proba(F)[:, 1]) for m in [_M['A']] + list(_M['C'])]
    SR = np.empty(100, int); SR[list(rank100)] = np.arange(100)
    num = np.arange(100); OR = np.argsort(o)[num // 10]; CR = np.argsort(c)[num % 10]
    VR = np.full(100, 99); VR[list(pool)[:40]] = np.arange(min(40, len(pool)))
    hh = np.array([v for v in h if v < 100], int)
    FR = _rank(np.bincount(hh, minlength=100).astype(float)); RR = _rank(np.bincount(hh[-100:], minlength=100).astype(float))
    lists = [SR < 40] + [t < 40 for t in team] + [VR < 40, (OR < 6) & (CR < 5), (OR < 8) & (CR < 5), FR < 40, RR < 40]
    V = np.sum(lists, axis=0)
    score = -SR + 2.0 * V
    top = [int(x) for x in np.argsort(-score, kind='stable')[:16]]
    get16.order48 = [int(x) for x in np.argsort(-score, kind='stable')[:48]]   # 🛡️ G1-16 / G2-16 / G3-16 (user 2026-12-20: 'each has 16' - 48 numbers, above the 40 cap by the user's choice)
    # 🔫 4 GUN BULLETS (user 2026-12-11): where SUPREME + its 4 team models agree most (sum of the 5 ranks);
    # chosen on older years 5.08%, LAST YEAR 5.79% (chance 4%) - about 1.4 sets a day, never 98%
    gun4 = [int(x) for x in np.argsort(SR + np.sum(team, axis=0), kind='stable')[:4]]
    get16.gun4 = gun4
    return top, {x: int(V[x]) for x in top}
