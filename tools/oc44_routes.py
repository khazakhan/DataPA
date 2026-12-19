"""OC 4x4 routes (user 2026-12-19 'apply and test from all the routes and find final fine formula').
Frozen design: learn = first 65% of each chart, tune = 65-90%, FINAL = newest 10% (judged once, at the end).
Routes: R0 controls (fixed digits, shuffled labels x3), R1 best single rule, R2 logistic formula (all / top-8 features),
R3 gradient boosting (4 settings, picked on tune), R4 per-set prior added, R5 ensemble R2+R3.
Winner re-checked on unseen sets (learn 1-12 -> 13-24 and back).  Output spl/oc44_routes.md
Usage: python3 tools/oc44_routes.py"""
import sys, time, math, json
import numpy as np
sys.path.insert(0, 'tools')
import oc44_study as o
from sklearn.linear_model import LogisticRegression

X, Y, M = o.load_feats(); o.SIDE = M[:, 1]; P = o.pair_rows(M); N = len(Y)
sets, frac = M[:, 0], M[:, 2] / M[:, 3]
L, T, F = frac < 0.65, (frac >= 0.65) & (frac < 0.90), frac >= 0.90
rl, rt, rf = (np.where(m)[0] for m in (L, T, F))
out = ['# OC 4x4 routes - find the final formula', '', f'{len(P)} rounds on the 24 DAY-24 charts; built {time.strftime("%Y-%m-%d %H:%M")}',
       'Learn = first 65% of each chart, tune = 65-90%, FINAL = newest 10% (judged once).  Chance 16%; FIXED-digit bar shown in R0.', '']
log = lambda s: (print(s, flush=True), out.append(s))
G = lambda S, m: o.grid_rate(S, Y, P, m)


def row(name, S, note=''):
    t, f = G(S, T), G(S, F)
    log(f'| {name} | {100*G(S, L)[0]:.2f}% | {100*t[0]:.2f}% | {100*f[0]:.2f}% | {100*f[1]:.1f}% | {100*f[2]:.1f}% | {note} |')
    return t[0], f[0]


def long_X(rows, Xs):
    Xl = Xs[rows].reshape(-1, Xs.shape[2]); dg = np.tile(np.arange(10), len(rows)); sd = np.repeat(o.SIDE[rows], 10)
    oh = np.zeros((len(Xl), 20)); oh[np.arange(len(Xl)), sd * 10 + dg] = 1
    return np.hstack([Xl, oh])


def long_y(rows, Yv): return (np.tile(np.arange(10), len(rows)) == np.repeat(Yv[rows], 10)).astype(int)


log('| route | learn | tune | **FINAL (newest 10%)** | FINAL OPEN 4 | FINAL CLOSE 4 | note |'); log('|---|---|---|---|---|---|---|')
# R0 controls
S = np.zeros((N, 10))
for sd in (0, 1): S[o.SIDE == sd] = np.bincount(Y[(o.SIDE == sd) & L], minlength=10)
row('R0 FIXED top-4 digits (0,1 most common) - the honest bar', S, 'no history used')
ctrl = []
for seed in (1, 2, 3):
    Ys = Y.copy(); Ys[rl] = np.random.RandomState(seed).permutation(Y[rl])
    m = o.fit_hgb(X, Ys, rl, seed=seed); S = np.zeros((N, 10)); S[rt] = o.pred_hgb(m, X, rt); S[rf] = o.pred_hgb(m, X, rf); S[rl] = 0
    ctrl.append(row(f'R0 CONTROL shuffled answers seed {seed}', S, 'must be ~ the bar'))
# R1 best single rule (picked on tune)
best = max(((G(sg * X[:, :, j] + 1e-6 * np.random.RandomState(0).rand(N, 10), T)[0], j, sg) for j in range(len(o.FEATS)) for sg in (1, -1)))
_, j, sg = best; S1 = sg * X[:, :, j] + 1e-6 * np.random.RandomState(0).rand(N, 10)
row(f'R1 best single rule ({"+" if sg > 0 else "-"}{o.FEATS[j]})', S1, 'picked on tune')
# R2 logistic formula
mu, sdv = X[rl].reshape(-1, X.shape[2]).mean(0), X[rl].reshape(-1, X.shape[2]).std(0) + 1e-9
Xz = (X - mu) / sdv
lr = LogisticRegression(C=0.05, max_iter=500).fit(long_X(rl, Xz), long_y(rl, Y))
S2 = np.zeros((N, 10))
for r in (rl, rt, rf): S2[r] = lr.decision_function(long_X(r, Xz)).reshape(len(r), 10)
coef = lr.coef_[0][:len(o.FEATS)]
row('R2 logistic formula, all 36 features', S2, 'linear = a written formula')
top8 = list(np.argsort(-np.abs(coef))[:8]); Xz8 = Xz[:, :, top8]
lr8 = LogisticRegression(C=0.05, max_iter=500).fit(long_X(rl, Xz8), long_y(rl, Y))
S2b = np.zeros((N, 10))
for r in (rl, rt, rf): S2b[r] = lr8.decision_function(long_X(r, Xz8)).reshape(len(r), 10)
row('R2b logistic formula, top 8 features only', S2b, ', '.join(o.FEATS[i] for i in top8))
# R3 gradient boosting, settings picked on tune
cfg = [dict(it=150, lr=0.05, leaves=7, msl=800), dict(it=200, lr=0.05, leaves=15, msl=400), dict(it=300, lr=0.03, leaves=31, msl=400), dict(it=400, lr=0.05, leaves=15, msl=200)]
best3 = None
for c in cfg:
    t0 = time.time(); m = o.fit_hgb(X, Y, rl, **c); S = np.zeros((N, 10))
    for r in (rl, rt, rf): S[r] = o.pred_hgb(m, X, r)
    t, f = row(f'R3 boosting {c}', S, f'{time.time()-t0:.0f}s')
    if best3 is None or t > best3[0]: best3 = (t, c, S)
S3 = best3[2]
# R4 per-set prior: add log of the set's own digit frequency so far (already in frall) -> test boosting + per-set digit z
S4 = S3 * (1 + 0 * S3)
S4 = np.log(S3 + 1e-9) + 0.5 * np.log(X[:, :, o.FEATS.index('frall')] + 0.01)
row('R4 R3 + per-set long-run digit prior', S4, 'weight 0.5')
# R5 ensemble (rank average R2 + R3)
rk = lambda S: np.argsort(np.argsort(S, 1), 1)
S5 = rk(S2) + rk(S3) + 1e-3 * S3
row('R5 ensemble R2 + R3 (rank average)', S5, '')
S5b = 0.5 * (S2 - S2.mean(1, keepdims=True)) / (S2.std(1, keepdims=True) + 1e-9) + (np.log(S3) - np.log(S3).mean(1, keepdims=True)) / (np.log(S3).std(1, keepdims=True) + 1e-9)
row('R5b ensemble 0.5*R2 + R3 (z scores)', S5b, '')
# pick winner on TUNE only
cands = {'R1': S1, 'R2': S2, 'R2b': S2b, 'R3': S3, 'R4': S4, 'R5': S5, 'R5b': S5b}
win = max(cands, key=lambda k: G(cands[k], T)[0]); Sw = cands[win]
fg, fo, fc, fn = G(Sw, F); bar = G(np.where(o.SIDE[:, None] == 0, np.bincount(Y[(o.SIDE == 0) & L], minlength=10), np.bincount(Y[(o.SIDE == 1) & L], minlength=10)).astype(float), F)[0]
log(''); log(f'**Winner on tune: {win}.  FINAL newest 10%: {100*fg:.2f}% of {fn} rounds (chance 16%, fixed-digit bar {100*bar:.2f}%, shuffled control {100*np.mean([c[1] for c in ctrl]):.2f}%).**')
log(f'z vs 16%: {o.zval(fg, fn):.2f};  z vs fixed bar: {o.zval(fg, fn, bar):.2f}')
log(f'per set on FINAL: ' + ', '.join(f'{s:02d} {100*G(Sw, F & (sets == s))[0]:.0f}%' for s in range(1, 25)))
log(f'sets above 16% on FINAL: {sum(G(Sw, F & (sets == s))[0] > 0.16 for s in range(1, 25))} of 24')
# unseen-set check of the winner type
log(''); log('## Unseen sets check (winner type retrained)'); log('| split | judge grid | fixed bar | shuffled control |'); log('|---|---|---|---|')
for nm, lm, jm in (('learn 1-12 -> judge 13-24', sets <= 12, sets > 12), ('learn 13-24 -> judge 1-12', sets > 12, sets <= 12)):
    a, b = np.where(lm)[0], np.where(jm)[0]
    m = o.fit_hgb(X, Y, a, **best3[1]); S = np.zeros((N, 10)); S[b] = o.pred_hgb(m, X, b)
    if win in ('R2', 'R2b', 'R5', 'R5b'):
        mu_, sd_ = X[a].reshape(-1, X.shape[2]).mean(0), X[a].reshape(-1, X.shape[2]).std(0) + 1e-9; Xq = (X - mu_) / sd_
        l2 = LogisticRegression(C=0.05, max_iter=500).fit(long_X(a, Xq), long_y(a, Y)); S2u = np.zeros((N, 10)); S2u[b] = l2.decision_function(long_X(b, Xq)).reshape(len(b), 10)
        if win == 'R2': S = S2u
        elif win in ('R5', 'R5b'): S = rk(S2u) + rk(S) + 1e-3 * S
    fb = np.zeros((N, 10))
    for sd in (0, 1): fb[o.SIDE == sd] = np.bincount(Y[(o.SIDE == sd) & lm], minlength=10)
    Ys = Y.copy(); Ys[a] = np.random.RandomState(7).permutation(Y[a]); mc = o.fit_hgb(X, Ys, a, **best3[1]); Sc = np.zeros((N, 10)); Sc[b] = o.pred_hgb(mc, X, b)
    log(f'| {nm} | {100*G(S, jm)[0]:.2f}% | {100*G(fb, jm)[0]:.2f}% | {100*G(Sc, jm)[0]:.2f}% |')
log(''); log('## Logistic formula weights (standardised features, + = favours the digit)')
log(' '.join(f'{o.FEATS[i]} {coef[i]:+.3f}' for i in np.argsort(-np.abs(coef))))
json.dump({'winner': win, 'gbm_cfg': best3[1], 'top8': [o.FEATS[i] for i in top8]}, open('spl/oc44_routes.json', 'w'))
open('spl/oc44_routes.md', 'w').write('\n'.join(out) + '\n'); print('saved spl/oc44_routes.md')
