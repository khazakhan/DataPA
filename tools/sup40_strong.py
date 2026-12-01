"""Strong part inside SUPREME-40 (user 2026-12-01 'have a look about supreme-40 if any strong').
24 sets: team out of fold (4 folds, every set unseen).  Sets 27-29: live saved model (never trained on them).
PASS RULE (written before the first run): a mark is STRONG only if its numbers are hit more often than the other
SUPREME-40 numbers on Sets 1-12 (z >= 2), AGAIN on 13-24 (z >= 2), and AGAIN on new Sets 27-29 (z >= 2); z = marked
share of the rounds SUPREME-40 held against marked/40.  Round filters: same, held rate of filtered v other rounds.
Positive on the new sets but z < 2 = only 'same direction', not proven.  The marks are fixed here, none is tuned.
Usage: python3 tools/sup40_strong.py <f4deep.pkl> <sup.npz> <extra.npz> <new.npz> <cache.npz>"""
import sys, os, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); K, y = Z['k'], Z['y']
X = np.hstack([Z['X'], np.load(sys.argv[3])['E']]); n = len(D); rk = np.array([d['k'] for d in D]); res = np.array([d['res'] for d in D])
assert (y.reshape(n, 100).argmax(1) == res).all() and (K[::100] == rk).all()
W = np.load(sys.argv[4]); XN = W['X']; rn = W['y'].reshape(-1, 100).argmax(1); kn = W['k'][::100]
if os.path.exists(sys.argv[5]): z = np.load(sys.argv[5]); P, Q = z['P'], z['Q']
else:
    base = dict(l2_regularization=1.0, early_stopping=True, validation_fraction=0.15); P = np.zeros((4, n, 100), np.float32)
    mk = lambda: [HGB(max_iter=1500, learning_rate=0.02, max_leaf_nodes=31, min_samples_leaf=2000, random_state=0, **base)] + [
        HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=a, min_samples_leaf=b, random_state=s, **base) for s, a, b in ((1, 31, 2000), (2, 15, 4000), (3, 47, 1000))]
    for q in range(4):
        te = list(range(6 * q + 1, 6 * q + 7)); tr = ~np.isin(K, te)
        for j, m in enumerate(mk()):
            P[j, np.isin(rk, te)] = m.fit(X[tr], y[tr]).predict_proba(X[~tr])[:, 1].reshape(-1, 100)
            print('fold', q, 'model', j, file=sys.stderr, flush=True)
    M = pickle.load(open('tools/supreme40_model.pkl', 'rb'))
    Q = np.stack([m.predict_proba(XN)[:, 1].reshape(-1, 100) for m in [M['A']] + M['C']])
    np.savez_compressed(sys.argv[5], P=P, Q=Q)
M = pickle.load(open('tools/supreme40_model.pkl', 'rb')); rank = lambda S: np.argsort(np.argsort(-S, 1, kind='stable'), 1)
def pack(P, X, res, ma, mc):
    T = P[0] / ma + P[1:].mean(0) / mc; F = X.reshape(len(res), 100, -1); worst = np.stack([rank(p) for p in P]).max(0)
    R = rank(T); share = T / T.sum(1, keepdims=True) * 100; ss = np.sort(share, 1)[:, ::-1]
    vote = F[:, :, 0] < 40; fff = (F[:, :, 4] < 8) & (F[:, :, 5] < 5); g25 = F[:, :, 3] > 0
    s = R < 40
    marks = {'top 1': R < 1, 'top 4': R < 4, 'top 5': R < 5, 'top 10': R < 10, 'top 20': R < 20, 'all 4 models rank it 1-10': worst < 10,
             'all 4 models rank it 1-20': worst < 20, 'all 4 models rank it 1-40': worst < 40, 'also in VOTE 40': vote, 'also in FFF-40': fff,
             'also in VOTE 40 and FFF-40': vote & fff, 'also in OPEN 2 x CLOSE 5': g25, 'also in NEW FINAL 4': F[:, :, 2] > 0,
             'top 10 + FFF-40': (R < 10) & fff, 'top 20 + VOTE 40 + FFF-40': (R < 20) & vote & fff,
             'score 1.3x+ average': share >= 1.3, 'score 1.5x+ average': share >= 1.5, 'score 1.8x+ average': share >= 1.8}
    rounds = {'top-40 share': ss[:, :40].sum(1), 'top-10 share': ss[:, :10].sum(1), 'models agree (numbers all 4 put in top 40)': ((worst < 40).sum(1)).astype(float)}
    return R, {k: v & s for k, v in marks.items()}, rounds
a = pack(P, X, res, P[0].mean(), P[1:].mean()); b = pack(Q, XN, rn, M['ma'], M['mc'])
G = [('1-12', a, res, rk <= 12), ('13-24', a, res, rk > 12), ('27-29', b, rn, kn > 0)]
def st(g, nm):
    _, (R, mk, _), r, m = g; A = mk[nm][m]; r = r[m]; hit = A[np.arange(len(r)), r]; held = R[m][np.arange(len(r)), r] < 40
    sz = A.sum(1); q = sz[held] / 40; v = (q * (1 - q)).sum()
    return sz.mean(), hit.mean(), hit.sum() / sz.sum(), (hit.sum() - q.sum()) / np.sqrt(v) if v else 0
print('# SUPREME-40: is any part strong?\n\nHeld rate of the full 40: ' + ', '.join(f'Sets {g[0]} {100*(g[1][0][g[3]][np.arange(g[3].sum()), g[2][g[3]]] < 40).mean():.2f}% of {g[3].sum()}' for g in G))
print('\n## Numbers (lift = hits per number v 1%; z v the other SUPREME-40 numbers)\n\n| Mark | size (new sets) | 1-12 lift, z | 13-24 lift, z | new 27-29 lift, z | new sets: pass rate (chance) | verdict |\n|---|---|---|---|---|---|---|')
for nm in a[1]:
    v = [st(g, nm) for g in G]; ok = all(t[3] >= 2 for t in v)
    old = all(t[3] >= 2 for t in v[:2])
    print(f'| {nm} | {v[2][0]:.1f} | ' + ' | '.join(f'{100*t[2]:.2f}x, {t[3]:+.2f}' for t in v) + f' | {100*v[2][1]:.2f}% ({v[2][0]:.1f}%) | ' + ('STRONG' if ok else 'same direction' if old and v[2][3] > 0 else 'no') + ' |')
print('\n## Rounds (held rate of the full 40; top 20% of rounds by strength, cut taken from Sets 1-12)\n\n| Filter | Sets 1-12 | 13-24 | 27-29 | verdict |\n|---|---|---|---|---|')
for nm in a[2]:
    cut = np.quantile(a[2][nm][rk <= 12], .8); c = []; zs = []
    for _, pk, r, m in G:
        h = (pk[0][np.arange(len(r)), r] < 40)[m]; s = (pk[2][nm] >= cut)[m]; x, w = h[s], h[~s]
        p = h.mean(); zz = (x.mean() - w.mean()) / np.sqrt(p * (1 - p) * (1 / max(1, len(x)) + 1 / max(1, len(w)))) if len(x) and len(w) else 0
        zs.append(zz); c.append(f'{100*x.mean() if len(x) else 0:.1f}% of {len(x)} v {100*w.mean():.1f}% (z {zz:+.2f})')
    print(f'| {nm} | ' + ' | '.join(c) + f" | {'STRONG' if min(zs) >= 2 else 'no'} |")
