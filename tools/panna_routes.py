"""PANNA routes (user 2026-12-20): within the true OPEN/CLOSE digit, rank its 22 pannas; top-K hit rate.
Frozen: learn first 65%, tune 65-90%, FINAL newest 10%.  Output spl/panna_routes.md"""
import sys, time, numpy as np
sys.path.insert(0, 'tools'); import panna_study as ps
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
z = np.load('spl/panna_feats.npz'); X, Y, M = z['X'], z['Y'], z['M']; N = len(Y); frac = M[:, 2] / M[:, 3]
L, T, F = frac < 0.65, (frac >= 0.65) & (frac < 0.9), frac >= 0.9
rl = np.where(L)[0]; out = []
def log(s): print(s, flush=True); out.append(s)
def topk(S, m, k): r = np.argsort(-S, 1, kind='stable')[:, :k]; return (r == Y[:, None]).any(1)[m].mean()
def row(nm, S):
    log(f'| {nm} | ' + ' | '.join(f'{100*topk(S, T, k):.1f} / **{100*topk(S, F, k):.1f}**' for k in (1, 2, 3, 5)) + ' |')
jit = 1e-6 * np.random.RandomState(0).rand(N, 22)
log('| method (tune / FINAL) | top 1 (chance 4.5%) | top 2 (9.1%) | top 3 (13.6%) | top 5 (22.7%) |'); log('|---|---|---|---|---|')
row('chance (random order)', np.random.RandomState(1).rand(N, 22))
row('BAR: most common pannas overall (learn part)', X[:, :, 0] + jit)
row('set\'s own frequency so far', X[:, :, 1] + 1e-3 * X[:, :, 0] + jit)
row('own last 200', X[:, :, 2] + 1e-3 * X[:, :, 0] + jit)
row('type only (single > double > triple)', X[:, :, 11] * 2 + X[:, :, 12] + jit)
def lX(Xs, rows): return Xs[rows].reshape(-1, Xs.shape[2])
def ly(rows, Yv): return (np.tile(np.arange(22), len(rows)) == np.repeat(Yv[rows], 22)).astype(int)
def gbm(Yv, seed=0):
    m = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=500, l2_regularization=1.0, random_state=seed)
    m.fit(lX(X, rl), ly(rl, Yv)); S = np.zeros((N, 22))
    for ch in np.array_split(np.arange(N), 6): S[ch] = m.predict_proba(lX(X, ch))[:, 1].reshape(len(ch), 22)
    return S
t0 = time.time(); Sg = gbm(Y); row('ML gradient boosting (20 features)', Sg); log(f'(boosting {time.time()-t0:.0f}s)')
mu, sd = lX(X, rl).mean(0), lX(X, rl).std(0) + 1e-9
lr = LogisticRegression(C=0.05, max_iter=600).fit((lX(X, rl) - mu) / sd, ly(rl, Y)); Sl = np.zeros((N, 22))
for ch in np.array_split(np.arange(N), 6): Sl[ch] = lr.decision_function((lX(X, ch) - mu) / sd).reshape(len(ch), 22)
row('ML logistic formula (20 features)', Sl)
rk = lambda S: np.argsort(np.argsort(S, 1), 1)
row('ML ensemble (logistic + boosting)', rk(Sg) + rk(Sl) + 1e-3 * Sg)
Ys = Y.copy(); Ys[rl] = np.random.RandomState(3).permutation(Y[rl]); row('CONTROL: boosting on shuffled answers', gbm(Ys, 1))
coef = lr.coef_[0]; log(''); log('logistic weights: ' + ', '.join(f'{ps.PF[i]} {coef[i]:+.3f}' for i in np.argsort(-np.abs(coef))[:12]))
open('spl/panna_routes.md', 'w').write('# PANNA within-digit routes\n\n' + '\n'.join(out) + '\n')
