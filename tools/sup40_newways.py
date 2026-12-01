"""New ways of predicting for SUPREME-40 (user 2026-12-01 'improvisation ... new ways of result prediction').
Not tried before: (1) SMOOTH decayed counts + neighbour / reverse / cut gaps, (2) RELATIVE in-round ranks, (3) CROSS-CHART
memory (what followed the same situation in OTHER charts), (4) EXTRA TREES, (5) NEURAL net, (6) CHART LEARNER (corrects
the team online inside each chart, only past rounds).  1-5 are blended 1:2 with the live team (4 folds of 6 unseen sets;
Sets 27-29 from models trained on all 24).  7 = all of 1-5 together.
PASS RULE (written before the run): the ONE idea with the best Sets 1-12 rate goes forward, and passes only if Sets 1-12 up
AND Sets 13-24 paired z >= +2 AND new Sets 27-29 up.  Anything else = page unchanged.  (13-24 and 27-29 were used before.)
Usage: python3 tools/sup40_newways.py <f4deep.pkl> <sup.npz> <extra.npz> <new.npz> <fullscan.npz> <cache.npz>"""
import sys, os, json, pickle, math, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB, ExtraTreesClassifier
from sklearn.neural_network import MLPClassifier
sys.path.insert(0, 'tools'); from openclose_study import seq_of, rank_all_of; from slot4_study import load
a = sys.argv; Z = np.load(a[2]); K, y = Z['k'], Z['y']; X = np.hstack([Z['X'], np.load(a[3])['E']]); n = len(y) // 100
W = np.load(a[4]); XN, yN, KN = W['X'], W['y'], W['k']; rk = np.r_[K[::100], KN[::100]]; F = np.load(a[5])
X = np.vstack([X, XN]); y = np.r_[y, yN]; res = y.reshape(-1, 100).argmax(1); del XN
TM = np.concatenate([F['full_main'], F['full_new']], 1); del F
D = pickle.load(open(a[1], 'rb')); SQ, pos, i = {}, [], 0
for k in range(1, 25):
    R = load(f'set{k:02d}'); rank_all_of(k, R); SQ[k] = seq_of(k)
    for r in R:
        if len([v for v in SQ[k][:r['pos']] if v is not None]) < 50 or not r.get('rank_all'): continue
        assert D[i]['k'] == k and D[i]['res'] == r['result']; pos.append(r['pos']); i += 1
assert i == n
for k in (27, 28, 29):
    SQ[k] = seq_of(k)
    for l in open(f'holdout_sets/set{k:02d}_inputs.jsonl'):
        r = json.loads(l)
        if r['pool'] and r['o'] and r['c'] and len(r['pool']) >= 40: pos.append(r['pos'])
assert len(pos) == len(rk) and all(SQ[k][p] == v for k, p, v in zip(rk, pos, res)); V = np.arange(100); T, U = V // 10, V % 10
rev = U * 10 + T; cut = (T + 5) % 10 * 10 + (U + 5) % 10
nb = [(T + x) % 10 * 10 + (U + z) % 10 for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1))]; HL = (8, 25, 80, 250)
code = lambda p, q: (q // 10 - p // 10) % 10 * 10 + (q % 10 - p % 10) % 10
smooth = np.zeros((len(pos), 100, 13), np.float32); ctx = np.zeros((len(pos), 3), int); rr = {}
for j, (k, p) in enumerate(zip(rk, pos)): rr[(k, p)] = j
TR = {}                                         # per chart: transitions (EP, prev, next)
for k, S in SQ.items():
    c = np.zeros((4, 100)); ct = np.zeros((2, 10)); cu = np.zeros((2, 10)); last = np.full(100, -400); L = 0; h = []; tr = []
    for p, v in enumerate(S):
        if v is None: continue
        j = rr.get((k, p))
        if j is not None:
            g = np.minimum(L - 1 - last, 400)
            smooth[j] = np.column_stack([*c, ct[0][T], ct[1][T], cu[0][U], cu[1][U], g[rev], g[cut], np.min([g[x] for x in nb], 0),
                                         c[2][rev] + c[2][cut], sum(c[2][x] for x in nb)]); ctx[j] = h[-1], h[-2], h[-3]
        if L >= 3 and not (k == 24 and p < 574): tr.append((h[-1], h[-2], h[-3], v))
        for m, x in enumerate(HL): c[m] *= .5 ** (1 / x); c[m][v] += 1
        for m, x in enumerate((15, 60)): ct[m] *= .5 ** (1 / x); cu[m] *= .5 ** (1 / x); ct[m][v // 10] += 1; cu[m][v % 10] += 1
        last[v] = L; L += 1; h.append(v)
    TR[k] = np.array(tr)
def tabs(ks):                                   # counts over charts ks, shapes (context, 100 answers)
    t = np.vstack([TR[k] for k in ks]); e, q, w, v = t.T; o1, o2 = code(q, e), code(e, v); out = []
    for cx, an in ((e, v), (q, v), (o1, o2), (e, o2), (code(w, q), o2), (o1, v)):
        M = np.zeros((100, 100)); np.add.at(M, (cx, an), 1); out.append(M)
    return out
FULL = {}
def cross(train, ks):                           # train chart never sees itself: its own table is taken out
    base = tabs(train); out = []
    for k in ks:
        M = [b - s for b, s in zip(base, tabs([k]))] if k in train else base; J = np.where(rk == k)[0]; f = np.zeros((len(J), 100, 6), np.float32)
        R = [(m + 1) / (m.sum(1, keepdims=True) + 100) * 100 for m in M]
        for x, j in enumerate(J):
            e, q, w = ctx[j]; cv = code(np.full(100, e), V); o1 = code(q, e)
            f[x] = np.column_stack([R[0][e], R[1][q], R[2][o1][cv], R[3][e][cv], R[4][code(w, q)][cv], R[5][o1]])
        out.append(f)
    return np.concatenate(out)
def rel(x): x = x.reshape(-1, 100, x.shape[-1]); return (np.argsort(np.argsort(x, 1, kind='stable'), 1) / 99.).astype(np.float32)
cont = [6, 7, 8, 9, 10] + list(range(23, 40)); hg = lambda s: HGB(max_iter=300, learning_rate=.05, max_leaf_nodes=31, min_samples_leaf=2000, l2_regularization=1., early_stopping=True, validation_fraction=.15, random_state=s)
NM = ['smooth', 'relative', 'cross-chart', 'extra trees', 'neural']
if os.path.exists(a[6]): P = np.load(a[6])['P']
else:
    P = np.zeros((5, len(rk), 100), np.float32); X3 = X.reshape(-1, 100, 40); RL = rel(X[:, cont])
    for q in range(5):
        te = list(range(6 * q + 1, 6 * q + 7)) if q < 4 else [27, 28, 29]; trk = [k for k in range(1, 25) if k not in te]
        a_, b_ = np.isin(rk, trk), np.isin(rk, te); yt = y.reshape(-1, 100)[a_].ravel()
        f = lambda A: A.reshape(-1, A.shape[-1])
        def run(i, A, B, m, w=None): m.fit(f(A), yt); P[i, b_] = m.predict_proba(f(B))[:, 1].reshape(-1, 100); print('fold', q, NM[i], file=sys.stderr, flush=True)
        run(0, np.concatenate([X3[a_], smooth[a_]], 2), np.concatenate([X3[b_], smooth[b_]], 2), hg(11))
        run(1, np.concatenate([X3[a_], RL[a_]], 2), np.concatenate([X3[b_], RL[b_]], 2), hg(12))
        # order of cross() = by chart number = order of rk
        run(2, np.concatenate([X3[a_], cross(trk, trk)], 2), np.concatenate([X3[b_], cross(trk, te)], 2), hg(13))
        run(3, X3[a_], X3[b_], ExtraTreesClassifier(120, min_samples_leaf=1500, max_features=.4, bootstrap=True, max_samples=.35, n_jobs=4, random_state=0))
        vp = X3[:, :, [0, 1, 2, 3, 4, 5, 17, 18, 19, 20, 21, 22]]; d = X3[:, :, 13:17]
        N = np.concatenate([RL, np.log1p(np.maximum(X3[:, :, cont], 0) * np.array([1.] * 5 + [100.] * 6 + [1.] * 11, np.float32)[:len(cont)]), vp, np.sin(d * .6283), np.cos(d * .6283), np.sin(d * 1.2566), np.cos(d * 1.2566)], 2).astype(np.float32)
        mu, sd = f(N[a_][::5]).mean(0), f(N[a_][::5]).std(0) + 1e-6; N = (N - mu) / sd
        run(4, N[a_], N[b_], MLPClassifier((48, 24), alpha=1e-3, batch_size=4096, learning_rate_init=1e-3, max_iter=6, random_state=0)); del N
    np.savez_compressed(a[6], P=P)
nz = lambda p: p / p.mean(1, keepdims=True); team = np.where(True, TM[0] / TM[0].mean() + TM[1:].mean(0) / TM[1:].mean(), 0)
def rank(s): return (np.argsort(-s, 1, kind='stable') == res[:, None]).argmax(1) + 1
def learner(lr):                                # chart learner: softmax correction, weights start at 0 in each chart
    X3 = X.reshape(-1, 100, 40); ix = [6, 8, 9, 34, 35, 38, 39, 24]; out = np.zeros_like(team); prev = None
    for j in range(len(rk)):
        if rk[j] != prev: th = np.zeros(len(ix)); prev = rk[j]
        z = np.log1p(np.minimum(X3[j][:, ix], 400)); z = (z - z.mean(0)) / (z.std(0) + 1e-6)
        s = np.log(team[j]) + z @ th; out[j] = s; p = np.exp(s - s.max()); p /= p.sum(); th += lr * (z[res[j]] - p @ z) - lr * .02 * th
    return out
C = {nm: team / team.mean() * 2 + P[i] / P[i].mean() for i, nm in enumerate(NM)}
C['all five'] = team / team.mean() * 2 + sum(p / p.mean() for p in P) / 5 * 2; C['chart learner .003'] = learner(.003); C['chart learner .01'] = learner(.01)
alone = {nm: rank(P[i]) for i, nm in enumerate(NM)}; r0 = rank(team); G = [('1-12', rk <= 12), ('13-24', (rk > 12) & (rk < 25)), ('27-29', rk > 25)]
print('# SUPREME-40: new ways\n\n| Idea | alone 1-12 / 13-24 / 27-29 | with team 1-12 | z | 13-24 | z | 27-29 | z |\n|---|---|---|---|---|---|---|---|')
print('| live team | | ' + ' | '.join(f'{100*(r0[m]<=40).mean():.2f}% | ' for _, m in G) + '|'); Q = {}
for nm, s in C.items():
    r = rank(s); Q[nm] = r; t = []; zs = []
    for _, m in G:
        x, w = r[m] <= 40, r0[m] <= 40; b, c = (x & ~w).sum(), (w & ~x).sum(); zz = (b - c) / math.sqrt(max(1, b + c)); t.append(f'{100*x.mean():.2f}% | {zz:+.2f}'); zs.append(zz)
    Q[nm] = (r, zs); print(f'| {nm} | ' + (' / '.join(f'{100*(alone[nm][m]<=40).mean():.2f}' for _, m in G) if nm in alone else '') + ' | ' + ' | '.join(t) + ' |')
best = max(Q, key=lambda k: (Q[k][0][G[0][1]] <= 40).mean()); zs = Q[best][1]
print(f'\nBest on Sets 1-12: {best}\n\nVERDICT: ' + ('PASS' if zs[0] > 0 and zs[1] >= 2 and zs[2] > 0 else 'FAIL - page unchanged'))
