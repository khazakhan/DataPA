"""SUPREME-40 new angles for 18+ / 24 a day (user 2026-11-30 'still check ... newly ideas with different angles').
Starting point = gap-fixed SUPREME-40 (23 + 17 features, 44.41%).  Same 4 folds of 6 sets (every set unseen).
LEARN = folds 1-2 (Sets 1-12) choose; PROVE = folds 3-4 (Sets 13-24) judge, paired vs gap-fixed.
  A slow-learn     lr 0.02, up to 1500 trees (early stopping stopped the current one at ~94)
  B recency        training rows weighted toward the later part of each set (newer behaviour counts more)
  C bag-3          average of 3 models trained on different validation splits / tree sizes
  D blend          gap-fixed score + w1 * FFF-40 cell + w2 * VOTE 40 place (w chosen on LEARN)
Usage: python3 tools/sup40_angles.py <f4deep.pkl> <sup.npz> <extra.npz> <oofE.npy>"""
import sys, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); K, y = Z['k'], Z['y']
XE = np.hstack([Z['X'], np.load(sys.argv[3])['E']]); PE = np.load(sys.argv[4])
n = len(D); rk = np.array([d['k'] for d in D]); res = np.array([d['res'] for d in D]); idx = np.arange(n)
learn = rk <= 12
top = lambda P: (np.argsort(-P, axis=1, kind='stable')[:, :40] == res[:, None]).any(1)
hE = top(PE)
by = {k: np.where(rk == k)[0] for k in range(1, 25)}; ND = min(len(v) for v in by.values())
def report(nm, h):
    a, b = int((h & ~hE)[~learn].sum()), int((hE & ~h)[~learn].sum())
    d = np.array([sum(int(h[by[k][-j]]) for k in by) for j in range(1, ND + 1)])
    print(f'| {nm} | {100*h[learn].mean():.2f}% ({100*(h[learn].mean()-hE[learn].mean()):+.2f}) | {100*h[~learn].mean():.2f}% '
          f'({100*(h[~learn].mean()-hE[~learn].mean()):+.2f}) | {(a-b)/np.sqrt(a+b) if a+b else 0:+.2f} | {d.mean():.2f} | {(d>=15).sum()} | {(d>=18).sum()} |', flush=True)
print('| variant | LEARN 1-12 (vs gap-fixed) | PROVE 13-24 (vs gap-fixed) | prove z | sets/day | days 15+ | days 18+ |\n|---|---|---|---|---|---|---|')
report('gap-fixed SUPREME-40 (now)', hE)
# D blend: cheap
G = np.zeros((n, 100), np.float32); VP = np.full((n, 100), 40, np.float32)
for i, d in enumerate(D):
    G[i, [t * 10 + u for t in d['o'][:8] for u in d['c'][:5]]] = 1; VP[i, d['pool'][:40]] = np.arange(40)
R = np.argsort(np.argsort(-PE, axis=1, kind='stable'), axis=1).astype(np.float32)   # 0 = best
best = (0, 0, hE[learn].mean())
for w1 in (0, 2, 4, 8, 12):
    for w2 in (0, 0.1, 0.2, 0.4):
        if w1 == w2 == 0: continue
        h = top(-(R - w1 * G + w2 * VP))
        if h[learn].mean() > best[2]: best = (w1, w2, h[learn].mean())
report(f'D blend (w1={best[0]}, w2={best[1]}, chosen on LEARN)', top(-(R - best[0] * G + best[1] * VP)) if best[:2] != (0, 0) else hE)
# model variants: 4 folds each
pos = np.zeros(n, np.float32)
for k in range(1, 25): ix = by[k]; pos[ix] = np.arange(len(ix)) / len(ix)
posrow = np.repeat(pos, 100)
def run(make, weight=None):
    P = np.zeros((n, 100), np.float32)
    for q in range(4):
        te = list(range(6 * q + 1, 6 * q + 7)); tr = ~np.isin(K, te)
        ps = []
        for m in make():
            m.fit(XE[tr], y[tr], sample_weight=None if weight is None else weight[tr]); ps.append(m.predict_proba(XE[np.isin(K, te)])[:, 1])
        P[np.isin(rk, te)] = np.mean(ps, 0).reshape(-1, 100)
        print('  fold', q, file=sys.stderr, flush=True)
    return P
base = dict(l2_regularization=1.0, early_stopping=True, validation_fraction=0.15)
PA = run(lambda: [HGB(max_iter=1500, learning_rate=0.02, max_leaf_nodes=31, min_samples_leaf=2000, random_state=0, **base)])
report('A slow-learn (lr 0.02, up to 1500 trees)', top(PA))
PB = run(lambda: [HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000, random_state=0, **base)], 0.5 + posrow)
report('B recency weight (0.5 old -> 1.5 new)', top(PB))
PC = run(lambda: [HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=ml, min_samples_leaf=msl, random_state=s, **base)
                  for s, ml, msl in ((1, 31, 2000), (2, 15, 4000), (3, 47, 1000))])
report('C bag-3 (3 seeds / tree sizes)', top(PC))
report('A+C average', top(PA / PA.mean() + PC / PC.mean()))
np.savez_compressed(sys.argv[4].replace('.npy', '_angles.npz'), PA=PA, PB=PB, PC=PC)
P18 = lambda p: sum(__import__('math').comb(24, j) * p**j * (1 - p)**(24 - j) for j in range(18, 25))
print('\nTheory (24 independent sets): days 18+ of 846 at per-round pass rate p: ' +
      ', '.join(f'p={p:.2f} -> {846*P18(p):.1f}' for p in (0.44, 0.45, 0.46, 0.48, 0.50, 0.60, 0.70)))
