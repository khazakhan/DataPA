"""FINAL 40 study (user 2026-11-29: 'it is final ... 18+ / 24 daily hits ... test all rounds from 0th to nth
of every set').  Every round of all 24 sets (54,709).  40-number builds:
  A 🔥 FFF-40 = OPEN 8 x CLOSE 5      B SUPREME top 40 (ML, each set scored by a model that never saw it)
  C HYBRID = SUPREME score x (1 + w) for FFF-40 cells (w chosen on Sets 1-12, proved on 13-24)
  D VOTE 40
Days are aligned from each set's end (day 1 = last result of every set); every day where all 24 sets have a
result is counted (846 days = the shortest set).  Reports sets passing per day: average, distribution,
days with 12+ / 15+ / 18+.  Usage: python3 tools/final40_study.py <f4deep.pkl> <sup.npz>"""
import sys, pickle, numpy as np
from math import comb
from sklearn.ensemble import HistGradientBoostingClassifier
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); X, y, K = Z['X'], Z['y'], Z['k']
n = len(D); rk = np.array([d['k'] for d in D]); P = np.zeros((n, 100), np.float32)
for q in range(4):
    te = list(range(6 * q + 1, 6 * q + 7)); tr = ~np.isin(K, te)
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000,
                                       l2_regularization=1.0, early_stopping=True, validation_fraction=0.15, random_state=0).fit(X[tr], y[tr])
    ri = np.where(np.isin(rk, te))[0]; P[ri] = m.predict_proba(X[np.isin(K, te)])[:, 1].reshape(-1, 100)
    print('fold', q, file=sys.stderr, flush=True)
G = np.zeros((n, 100), bool); VO = np.zeros((n, 100), bool); res = np.array([d['res'] for d in D])
for i, d in enumerate(D):
    G[i, [t * 10 + u for t in d['o'][:8] for u in d['c'][:5]]] = True; VO[i, d['pool'][:40]] = True
def topk(S):
    t = np.argsort(-S, axis=1, kind='stable')[:, :40]; return (t == res[:, None]).any(1)
learn = rk <= 12
best_w, best_h = 0, -1
for w in (0.05, 0.1, 0.2, 0.3, 0.5, 1.0, 2.0):
    h = topk(P * (1 + w * G))[learn].mean()
    if h > best_h: best_w, best_h = w, h
B = {'A 🔥 FFF-40 (OPEN 8 x CLOSE 5)': G[np.arange(n), res], 'B SUPREME top 40 (ML)': topk(P),
     f'C HYBRID ML + FFF-40 (w={best_w}, chosen on Sets 1-12)': topk(P * (1 + best_w * G)), 'D VOTE 40': VO[np.arange(n), res]}
by = {k: np.where(rk == k)[0] for k in range(1, 25)}; ND = min(len(v) for v in by.values())
print(f'Rounds {n}; days with all 24 sets: {ND}\n')
print('| 40-number build | Sets 1-12 | Sets 13-24 | all rounds | avg sets/day | best day | days 12+ | days 15+ | **days 18+** |\n|---|---|---|---|---|---|---|---|---|')
for nm, h in B.items():
    days = np.array([sum(h[by[k][-b]] for k in by) for b in range(1, ND + 1)])
    print(f'| {nm} | {100*h[learn].mean():.2f}% | {100*h[~learn].mean():.2f}% | {100*h.mean():.2f}% | {days.mean():.2f} | {days.max()} | '
          f'{(days>=12).sum()} | {(days>=15).sum()} | **{(days>=18).sum()} of {ND}** |')
    if nm.startswith('B') or nm.startswith('A'):
        print('|   distribution | ' + ' '.join(f'{v}:{(days==v).sum()}' for v in range(days.min(), days.max() + 1)) + ' | | | | | | | |')
P18 = lambda p: sum(comb(24, j) * p**j * (1 - p)**(24 - j) for j in range(18, 25))
print(f'\nTheory: per-set pass rate p -> chance of 18+ of 24 on one day: p=0.40 {100*P18(.40):.3f}%, p=0.44 {100*P18(.44):.3f}%, '
      f'p=0.60 {100*P18(.60):.1f}%, p=0.73 {100*P18(.73):.0f}%, p=0.83 {100*P18(.83):.0f}%')
for N in (40, 50, 60, 70, 75, 80):
    h = (np.argsort(-P, axis=1, kind='stable')[:, :N] == res[:, None]).any(1)
    days = np.array([sum(h[by[k][-b]] for k in by) for b in range(1, ND + 1)])
    print(f'SUPREME top {N}: {100*h.mean():.1f}% -> avg {days.mean():.1f} sets/day, days 18+: {(days>=18).sum()} of {ND} ({100*(days>=18).mean():.0f}%)')
