"""Guaranteed-number search, step 1 (user 2026-11-29: 'audit with NEW rules ... find the guaranteed numbers').
For every round of the 24 sets and every number 0-99, boolean signals built ONLY from data before the round.
Saves holdout_sets/guarantee_features.npz (X: rows x features, y: hit, set, round id).
Usage: python3 tools/guarantee_features.py"""
import sys, os
import numpy as np
from collections import Counter, defaultdict
sys.path.insert(0, 'tools')
from slot4_study import load
from openclose_study import rank_all_of, seq_of
src = open('DataProcessing.py').read()
a = src.index("            _fl2 = [v for v in (_RRR3_PREV.get('flat') or []) if v is not None]")
b = src.index("            _RRR3_PREV['oc_final2'] = _oc2")
block = '\n'.join(l[12:] for l in src[a:b].splitlines())
V = np.arange(100); VT, VU = V // 10, V % 10
cut = lambda d: (d + 5) % 10
def fam(v):
    t, u = divmod(v, 10)
    if t == u: return 'dd'
    if u == cut(t): return 'hc'
    return tuple(sorted({min(t, cut(t)), min(u, cut(u))}))
FAM = [fam(v) for v in range(100)]
names = []; first = True
Xs, ys, sets, rids = [], [], [], []
rid = 0
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); S = seq_of(k)
    R = [r for r in R if r.get('rank_all')]
    seen_last = {}; cnt = Counter(); tr1 = defaultdict(Counter); tr2 = defaultdict(Counter); hist = []; p0 = 0
    for r in R:
        pos = r['pos']
        for j in range(p0, pos):                       # grow history up to (not incl.) this round
            x = S[j]
            if x is None: continue
            if len(hist) >= 1: tr1[hist[-1]][x] += 1
            if len(hist) >= 2: tr2[(hist[-2], hist[-1])][x] += 1
            hist.append(x); seen_last[x] = len(hist) - 1; cnt[x] += 1
        p0 = pos
        if len(hist) < 50: continue
        e, ro = hist[-1], hist[-2]; n = len(hist)
        g = {'_RRR3_PREV': {'flat': list(hist)}, '_vote_all': r['rank_all']}; exec(block, g)
        op, cl = g['_oc2']['open'], g['_oc2']['close']
        ra = r['rank_all']; rk = np.full(100, 100); rk[ra] = np.arange(len(ra))
        f4 = set(r['final4']); st = r.get('strong') or []
        F = {}
        for tag, z in (('EP', e), ('ROOT', ro)):
            zt, zu = divmod(z, 10)
            F[f'={tag}'] = V == z
            F[f'rev {tag}'] = V == zu * 10 + zt
            F[f'cutboth {tag}'] = V == cut(zt) * 10 + cut(zu)
            F[f'cut tens {tag}'] = V == cut(zt) * 10 + zu
            F[f'cut units {tag}'] = V == zt * 10 + cut(zu)
            F[f'cut rev {tag}'] = V == cut(zu) * 10 + cut(zt)
            F[f'same tens {tag}'] = VT == zt
            F[f'same units {tag}'] = VU == zu
            F[f'tens=units of {tag}'] = VT == zu
            F[f'units=tens of {tag}'] = VU == zt
            F[f'family {tag}'] = np.array([FAM[v] == FAM[z] for v in range(100)])
            F[f'digit sum {tag}'] = (VT + VU) % 10 == (zt + zu) % 10
            for d in range(10):
                F[f'tens step {d} {tag}'] = (VT - zt) % 10 == d
                F[f'units step {d} {tag}'] = (VU - zu) % 10 == d
        # chart grid: same column 1/2 rows back, diagonals, whole previous row
        for nm, off in (('col-1', 7), ('col-2', 14), ('diag 6', 6), ('diag 8', 8), ('col-3', 21)):
            x = S[pos - off] if pos - off >= 0 else None
            F[f'= {nm}'] = (V == x) if x is not None else np.zeros(100, bool)
            if x is not None:
                F[f'family {nm}'] = np.array([FAM[v] == FAM[x] for v in range(100)])
            else:
                F[f'family {nm}'] = np.zeros(100, bool)
        row = set(x for x in S[max(0, pos - 7):pos] if x is not None)
        F['in last 7 cells'] = np.isin(V, list(row))
        colv = set(S[pos - 7 * i] for i in range(1, 5) if pos - 7 * i >= 0 and S[pos - 7 * i] is not None)
        F['in column last 4 rows'] = np.isin(V, list(colv))
        # transitions seen before
        t1 = tr1[e]; t2 = tr2[(ro, e)]
        F['followed EP before'] = np.array([t1[v] > 0 for v in range(100)])
        F['followed EP 2+ times'] = np.array([t1[v] >= 2 for v in range(100)])
        F['followed ROOT->EP before'] = np.array([t2[v] > 0 for v in range(100)])
        # recency / gap
        gap = np.array([n - 1 - seen_last.get(v, -10**6) for v in range(100)])
        for w in (7, 14, 30):
            F[f'seen last {w}'] = gap < w
        F['gap >= 100'] = gap >= 100
        F['gap >= 200'] = gap >= 200
        c = np.array([cnt[v] for v in range(100)]); q = np.argsort(np.argsort(-c, kind='stable'), kind='stable')
        F['hot top 10 all'] = q < 10
        F['cold bottom 10 all'] = q >= 90
        # the script's own lists
        for N in (1, 4, 12, 40):
            F[f'vote top {N}'] = rk < N
        F['vote bottom 30'] = rk >= len(ra) - 30
        F['FINAL 4'] = np.isin(V, list(f4)); F['KING'] = V == r.get('king', -1)
        F['STRONG 20'] = np.isin(V, st); F['STRONG 5'] = np.isin(V, st[:5])
        for N in (1, 2, 4):
            F[f'OPEN {N}'] = np.isin(VT, op[:N]); F[f'CLOSE {N}'] = np.isin(VU, cl[:N])
        F['double'] = VT == VU
        if first:
            names = list(F); first = False
        Xs.append(np.stack([F[nm] for nm in names], 1)); ys.append(V == r['result'])
        sets.append(np.full(100, k)); rids.append(np.full(100, rid)); rid += 1
    print(f'set {k} done, rounds so far {rid}', file=sys.stderr, flush=True)
X = np.concatenate(Xs).astype(bool); y = np.concatenate(ys); st_ = np.concatenate(sets); rd = np.concatenate(rids)
np.savez_compressed('holdout_sets/guarantee_features.npz', X=X, y=y, set=st_, rid=rd, names=np.array(names))
print(X.shape, len(names))
