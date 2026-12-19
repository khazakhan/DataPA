"""OC 4x4 round 2 (user 2026-12-20 'check some more deep improvisation'): new features, set identity, recency weights,
separate side models, bagging, grid shapes.  Same frozen split as round 1 (learn <65%, tune 65-90%, FINAL newest 10%).
NOTE: FINAL 10% was looked at once in round 1 -> pick only on TUNE; a change is adopted only if it wins on TUNE and on FINAL
and on unseen sets.   Output spl/oc44_routes2.md      Usage: python3 tools/oc44_routes2.py"""
import sys, time, math, json
import numpy as np
sys.path.insert(0, 'tools')
import oc44_study as o
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier

z = np.load('spl/oc44_feats2.npz'); X2, Y, M = z['X'], z['Y'], z['M']; X1 = X2[:, :, :len(o.FEATS)]
SIDE = M[:, 1]; o.SIDE = SIDE; P = o.pair_rows(M); N = len(Y); sets, frac = M[:, 0], M[:, 2] / M[:, 3]
L, T, F = frac < 0.65, (frac >= 0.65) & (frac < 0.90), frac >= 0.90
rl = np.where(L)[0]; ALL = np.arange(N)
G = lambda S, m: o.grid_rate(S, Y, P, m)
out = ['# OC 4x4 round 2 - deeper improvements', '', f'{len(P)} rounds; {time.strftime("%Y-%m-%d %H:%M")}; learn <65%, tune 65-90%, FINAL newest 10%', '',
       '| route | learn | tune | **FINAL** | FINAL OPEN 4 | FINAL CLOSE 4 | note |', '|---|---|---|---|---|---|---|']
log = lambda s: (print(s, flush=True), out.append(s))
rk = lambda S: np.argsort(np.argsort(S, 1), 1)


def lX(Xs, rows, setid=False):
    Xl = Xs[rows].reshape(-1, Xs.shape[2]); dg = np.tile(np.arange(10), len(rows)); sd = np.repeat(SIDE[rows], 10)
    cols = [Xl, sd[:, None], dg[:, None]]
    if setid: cols.append(np.repeat(sets[rows], 10)[:, None])
    return np.hstack(cols)


def ly(rows): return (np.tile(np.arange(10), len(rows)) == np.repeat(Y[rows], 10)).astype(int)


def gbm(Xs, rows, seed=0, setid=False, w=None, maxf=1.0):
    nf = Xs.shape[2] + 2 + setid; cat = [False] * nf
    cat[-1 if setid else nf - 1] = False
    if setid: cat[-1] = True
    m = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.05, max_leaf_nodes=7, min_samples_leaf=800, l2_regularization=1.0,
                                       random_state=seed, categorical_features=cat if setid else None, max_features=maxf)
    m.fit(lX(Xs, rows, setid), ly(rows), sample_weight=None if w is None else np.repeat(w, 10))
    S = np.zeros((N, 10))
    for ch in np.array_split(ALL, 8): S[ch] = m.predict_proba(lX(Xs, ch, setid))[:, 1].reshape(len(ch), 10)
    return S


def logit(Xs, rows, w=None):
    mu, sd = Xs[rows].reshape(-1, Xs.shape[2]).mean(0), Xs[rows].reshape(-1, Xs.shape[2]).std(0) + 1e-9; Xz = (Xs - mu) / sd
    def lx(r):
        Xl = Xz[r].reshape(-1, Xz.shape[2]); oh = np.zeros((len(Xl), 20)); oh[np.arange(len(Xl)), np.repeat(SIDE[r], 10) * 10 + np.tile(np.arange(10), len(r))] = 1
        return np.hstack([Xl, oh])
    m = LogisticRegression(C=0.05, max_iter=600).fit(lx(rows), ly(rows), sample_weight=None if w is None else np.repeat(w, 10))
    S = np.zeros((N, 10))
    for ch in np.array_split(ALL, 8): S[ch] = m.decision_function(lx(ch)).reshape(len(ch), 10)
    return S


def row(name, S, note=''):
    a, t, f = G(S, L)[0], G(S, T)[0], G(S, F)
    log(f'| {name} | {100*a:.2f}% | {100*t:.2f}% | {100*f[0]:.2f}% | {100*f[1]:.1f}% | {100*f[2]:.1f}% | {note} |'); return t


R = {}
t0 = time.time(); g1, l1 = gbm(X1, rl), logit(X1, rl); R['V1'] = rk(g1) + rk(l1) + 1e-3 * g1
row('V1 current formula (36 features, logistic+boosting)', R['V1'], f'reference {time.time()-t0:.0f}s')
t0 = time.time(); g2, l2 = gbm(X2, rl), logit(X2, rl); R['V2'] = rk(g2) + rk(l2) + 1e-3 * g2
row('V2 + 18 new features (54)', R['V2'], f'{time.time()-t0:.0f}s')
row('V2a boosting only (54)', g2, ''); row('V2b logistic only (54)', l2, '')
t0 = time.time(); g3 = gbm(X2, rl, setid=True); R['V3'] = rk(g3) + rk(l2) + 1e-3 * g3
row('V3 V2 + set identity', R['V3'], f'{time.time()-t0:.0f}s')
w = np.exp((frac[rl] - 0.65) / 0.25); t0 = time.time(); g4, l4 = gbm(X2, rl, w=w), logit(X2, rl, w=w); R['V4'] = rk(g4) + rk(l4) + 1e-3 * g4
row('V4 V2 + recent rounds weighted higher', R['V4'], f'{time.time()-t0:.0f}s')
t0 = time.time(); g5 = np.zeros((N, 10)); l5 = np.zeros((N, 10))
for sd in (0, 1):
    r_ = rl[SIDE[rl] == sd]; gg, ll = gbm(X2, r_), logit(X2, r_); g5[SIDE == sd] = gg[SIDE == sd]; l5[SIDE == sd] = ll[SIDE == sd]
R['V5'] = rk(g5) + rk(l5) + 1e-3 * g5; row('V5 V2 with separate OPEN / CLOSE models', R['V5'], f'{time.time()-t0:.0f}s')
t0 = time.time(); gb = np.mean([gbm(X2, rl, seed=s_, maxf=0.7) for s_ in range(5)], 0); R['V6'] = rk(gb) + rk(l2) + 1e-3 * gb
row('V6 V2 bagged (5 boosting models, 70% features each)', R['V6'], f'{time.time()-t0:.0f}s')
win = max(R, key=lambda k: G(R[k], T)[0]); Sw = R[win]
log(''); log(f'**Winner on TUNE: {win}** (tune {100*G(Sw, T)[0]:.2f}% vs V1 {100*G(R["V1"], T)[0]:.2f}%); FINAL {100*G(Sw, F)[0]:.2f}% vs V1 {100*G(R["V1"], F)[0]:.2f}%')
# paired comparison on FINAL rounds: where exactly one of them hits
def hits(S, m):
    top = np.argsort(-S, 1, kind='stable')[:, :4]; ins = (top == Y[:, None]).any(1); h = ins[P[:, 0]] & ins[P[:, 1]]; return h[m[P[:, 0]]]
for nm, m in (('TUNE', T), ('FINAL', F)):
    a, b = hits(Sw, m), hits(R['V1'], m); wn, ls = int((a & ~b).sum()), int((~a & b).sum())
    log(f'{nm}: {win} alone hit {wn}, V1 alone hit {ls}; sign test z {(wn - ls) / math.sqrt(max(1, wn + ls)):.2f}')
# grid shapes (16 numbers each) with the winner's scores
log(''); log('## 16-number shapes with the winner scores (FINAL)'); log('| shape | FINAL | tune |'); log('|---|---|---|')
gw = {'V1': g1, 'V2': g2, 'V3': g3, 'V4': g4, 'V5': g5, 'V6': gb}[win]
pr = gw / gw.sum(1, keepdims=True)
for a_, b_ in ((4, 4), (5, 3), (3, 5)):
    def shp(m):
        oo = np.argsort(-Sw, 1, kind='stable'); ino = (oo[:, :a_] == Y[:, None]).any(1); inc = (oo[:, :b_] == Y[:, None]).any(1)
        return (ino[P[:, 0]] & inc[P[:, 1]])[m[P[:, 0]]].mean()
    log(f'| OPEN {a_} x CLOSE {b_} | {100*shp(F):.2f}% | {100*shp(T):.2f}% |')
def best16(m):
    po, pc = pr[P[:, 0]], pr[P[:, 1]]; J = po[:, :, None] * pc[:, None, :]; J = J.reshape(len(P), 100)
    top = np.argsort(-J, 1)[:, :16]; res = Y[P[:, 0]] * 10 + Y[P[:, 1]]; return (top == res[:, None]).any(1)[m[P[:, 0]]].mean()
log(f'| best 16 numbers (no grid) | {100*best16(F):.2f}% | {100*best16(T):.2f}% |')
# unseen sets for winner vs V1
log(''); log('## Unseen sets (winner vs V1, retrained)'); log('| split | V1 | winner |'); log('|---|---|---|')
for nm, lm, jm in (('learn 1-12 -> judge 13-24', sets <= 12, sets > 12), ('learn 13-24 -> judge 1-12', sets > 12, sets <= 12)):
    a = np.where(lm)[0]; v1 = rk(gbm(X1, a)) + rk(logit(X1, a))
    Xw = X1 if win == 'V1' else X2
    if win == 'V3': sw = rk(gbm(X2, a, setid=True)) + rk(logit(X2, a))
    elif win == 'V6': sw = rk(np.mean([gbm(X2, a, seed=s_, maxf=0.7) for s_ in range(5)], 0)) + rk(logit(X2, a))
    else: sw = rk(gbm(Xw, a)) + rk(logit(Xw, a))
    log(f'| {nm} | {100*G(v1, jm)[0]:.2f}% | {100*G(sw, jm)[0]:.2f}% |')
json.dump({'winner': win}, open('spl/oc44_routes2.json', 'w'))
open('spl/oc44_routes2.md', 'w').write('\n'.join(out) + '\n'); print('saved spl/oc44_routes2.md')
