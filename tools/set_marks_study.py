"""⭐ STRONG / ⚠️ WEAK marks for our 24 sets (user 2026-12-23: "same as SHUBHODAYAM ... for our regular 1-24 too, very deeply").
Every number is from a FAIR held-out test where the set was predicted by a model that never saw that set:
  DEEP SUPREME-40 : ~/.cache/datascinceanal/sup40_deep_scores.pkl (4 folds by sets, live DEEP team recipe, 54,709 rounds)
  KK-OC4x4RGUN    : new 4-fold-by-sets run of the live OC recipe (LR C 0.05 + boosting 150/7/800, rank average) on spl/oc44_feats.npz
  KK-PANNA 12+12  : 3 most common pannas of each OC digit (tools/panna_freq.json) on those same unseen grids, panel lined up by jodi
Each set is judged on its whole history AND on each half (older / newer) - a mark needs both halves.
Usage: python3 tools/set_marks_study.py  -> spl/set_marks.json + spl/set_marks.md"""
import os, sys, json, pickle, math, warnings
import numpy as np
warnings.filterwarnings('ignore')
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import oc44, oc44_study as o, panna, panna_study as ps
from sklearn.linear_model import LogisticRegression
SETS = [f'{i:02d}' for i in range(1, 25)]
rk = lambda S: np.argsort(np.argsort(S, 1), 1)

# ---------- 1. DEEP SUPREME-40 (saved held-out scores)
C = os.path.expanduser('~/.cache/datascinceanal')
O = pickle.load(open(f'{C}/sup40_oof.pkl', 'rb')); K, RES = O['k'].astype(int), O['res'].astype(int)
SD = pickle.load(open(f'{C}/sup40_deep_scores.pkl', 'rb'))['DEEP']
deep_hit = (np.argsort(-SD, 1)[:, :40] == RES[:, None]).any(1)
R = {s: {} for s in SETS}
for s in SETS:
    h = deep_hit[K == int(s)]; m = len(h)
    R[s]['deep'] = [float(h.mean()), float(h[:m // 2].mean()), float(h[m // 2:].mean()), m]
print('DEEP all', round(deep_hit.mean() * 100, 2), flush=True)

# ---------- 2. OC 4x4, 4 folds by sets
X, Y, M = o.load_feats(); o.SIDE = M[:, 1]; Sx = np.zeros((len(Y), 10))
for q in range(4):
    te_sets = list(range(6 * q + 1, 6 * q + 7)); te = np.isin(M[:, 0], te_sets); tr = ~te
    mu = X[tr].reshape(-1, X.shape[2]).mean(0); sd = X[tr].reshape(-1, X.shape[2]).std(0) + 1e-9
    lr = LogisticRegression(C=0.05, max_iter=500).fit(oc44.long_X((X[tr] - mu) / sd, M[tr, 1]), (np.tile(np.arange(10), tr.sum()) == np.repeat(Y[tr], 10)).astype(int))
    pl = lr.decision_function(oc44.long_X((X[te] - mu) / sd, M[te, 1])).reshape(-1, 10)
    gb = o.fit_hgb(X, Y, np.where(tr)[0], **oc44.CFG); pg = o.pred_hgb(gb, X, np.where(te)[0])
    Sx[te] = rk(pl) + rk(pg) + 1e-3 * pg; print('OC fold', q, flush=True)
top4 = np.argsort(-Sx, 1, kind='stable')[:, :4]; ins = (top4 == Y[:, None]).any(1)
P = o.pair_rows(M); oo, cc = ins[P[:, 0]], ins[P[:, 1]]; js = oo & cc
grid = {}                                                     # (set, t) -> (open4, close4)
for (io, ic) in P: grid[(int(M[io, 0]), int(M[io, 2]))] = (set(top4[io].tolist()), set(top4[ic].tolist()))
print('OC all', round(js.mean() * 100, 2), flush=True)
for s in SETS:
    mm = M[P[:, 0], 0] == int(s); h = js[mm]; m = len(h)
    R[s]['oc'] = [float(h.mean()), float(h[:m // 2].mean()), float(h[m // 2:].mean()), m]
    R[s]['open4'] = float(oo[mm].mean()); R[s]['close4'] = float(cc[mm].mean())

# ---------- 3. PANNA on the unseen grids (panel lined up with the jodi chart from the newest end)
PSQ = ps.seqs(); TOP = {d: panna.top(d) for d in range(10)}; allp = []
for s in SETS:
    seq = [v for v, _, _ in o.load_set(s)]; pn = PSQ[s]; i, j = len(seq) - 1, len(pn) - 1; hits = []
    while i >= 60 and j >= 0:
        jo = int(f'{ps.ank(pn[j][0])}{ps.ank(pn[j][1])}')
        if jo == seq[i] and (int(s), i) in grid:
            od, cd = grid[(int(s), i)]
            hits.append((pn[j][0] in [p for d in od for p in TOP[d]], pn[j][1] in [p for d in cd for p in TOP[d]])); i -= 1; j -= 1
        elif jo == seq[i]: i -= 1; j -= 1
        else:                                                  # resync: skip the side that is ahead (look 3 back)
            if any(j - k >= 0 and int(f'{ps.ank(pn[j-k][0])}{ps.ank(pn[j-k][1])}') == seq[i] for k in (1, 2, 3)): j -= 1
            else: i -= 1
    hits = hits[::-1]; m = len(hits); a = np.array(hits, float) if hits else np.zeros((0, 2)); both = a.mean(1) if m else a
    R[s]['panna'] = [float(both.mean()), float(both[:m // 2].mean()), float(both[m // 2:].mean()), m] if m else [0, 0, 0, 0]
    R[s]['popen'] = float(a[:, 0].mean()) if m else 0; R[s]['pclose'] = float(a[:, 1].mean()) if m else 0; allp += hits
print('PANNA all (per side)', round(100 * np.mean(allp), 2), 'n days', len(allp), flush=True)

# ---------- marks: STRONG = both halves at least STRONG_AT; WEAK = whole history at most WEAK_AT, or a half under chance
RULE = {'deep': (0.40, 0.47, 0.425), 'oc': (0.16, 0.21, 0.17), 'panna': (0.0545, 0.095, 0.07)}   # chance, strong (both halves), weak (all)
def mark(k, r):
    ch, st, wk = RULE[k]
    if r[1] >= st and r[2] >= st: return 'STRONG'
    if r[0] <= wk or min(r[1], r[2]) < ch: return 'WEAK'
    return ''
for s in SETS:
    for k in RULE: R[s][k + '_mark'] = mark(k, R[s][k])
# does an older-half ranking carry into the newer half?  (Spearman of halves across the 24 sets)
def spear(k):
    a = np.array([R[s][k][1] for s in SETS]); b = np.array([R[s][k][2] for s in SETS])
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b)); return float(np.corrcoef(ra, rb)[0, 1])
SP = {k: spear(k) for k in RULE}
json.dump({'made': __import__('datetime').date.today().isoformat(), 'rule': RULE, 'halves_spearman': SP, 'sets': R}, open('spl/set_marks.json', 'w'), indent=1)
NM = {}
try:
    import ast, re as _re; NM = ast.literal_eval(_re.search(r"^NAMES = (\{.*?\})$", open("tools/day24.py").read(), _re.M | _re.S).group(1))
except Exception: pass
f = lambda r: f'{100*r[0]:.1f}% ({100*r[1]:.0f} / {100*r[2]:.0f})'
L = ['# ⭐ STRONG / ⚠️ WEAK marks – our 24 sets (fair held-out, each set predicted by a model that never saw it)', '',
     f'Made {__import__("datetime").date.today()}. Cell = whole history (older half / newer half). STRONG = both halves at or above the strong line; WEAK = whole history at or below the weak line, or a half under chance.', '',
     '| list | chance | STRONG line (both halves) | WEAK line (all) | older-half rank v newer-half rank (Spearman) |', '|---|---|---|---|---|']
for k, (ch, st, wk) in RULE.items(): L.append(f'| {k} | {100*ch:.2f}% | {100*st:.1f}% | {100*wk:.1f}% | {SP[k]:+.2f} |')
L += ['', '| Set | DEEP SUPREME-40 | mark | OC 4x4 | mark | PANNA (per side) | mark | rounds 40 / OC / panna days |', '|---|---|---|---|---|---|---|---|']
for s in SETS:
    r = R[s]; L.append(f'| {s} {NM.get(s, "")} | {f(r["deep"])} | {r["deep_mark"]} | {f(r["oc"])} | {r["oc_mark"]} | {f(r["panna"])} | {r["panna_mark"]} | {r["deep"][3]} / {r["oc"][3]} / {r["panna"][3]} |')
open('spl/set_marks.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
