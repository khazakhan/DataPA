"""24-CHART SPECIALIST test (user 2026-12-02: improve Sets 1-24 only).  RULE written before scoring (holdout_sets/
specialist24_rule.md).  For each of Sets 1-24 separately: LEARN = the chart's first 80% of rounds, TEST = its last 20%.
Base = the live SUPREME-40 team score of every round from models that never saw that chart (4 folds, fullscan cache).
S1 (one tweak per chart): score = base_z + w * feature_z (both standardised inside the round), one of the 40 SUPREME
   features and w in {-1, -.5, -.25, .25, .5, 1}, or no tweak; picked on LEARN only, kept only if it adds 1%+ held on LEARN.
S2 (own model per chart): a small model (HGB 100 trees, 15 leaves, min leaf 200) fit on the chart's LEARN rounds only,
   blended 1 : 2 with the base (z scores).
PASS (each, two ideas so z >= 2.24): TEST rounds of all 24 charts together, top 40 held, paired z v live >= +2.24 AND
   not worse on more than 8 of 24 charts.  Report only; if one passes, ask the user before the page changes.
Usage: python3 tools/specialist24_test.py <cache dir> <out.md> [--check]
   --check: code check inside LEARN only (first 60% -> 60-80%); the TEST 20% is not touched."""
import sys, os, math, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
C, OUT = sys.argv[1:3]; CHECK = '--check' in sys.argv
Z = np.load(f'{C}/sup.npz'); K = Z['k'][::100]; y = Z['y'].reshape(-1, 100); res = y.argmax(1)
X = np.hstack([Z['X'], np.load(f'{C}/extra.npz')['E']]).reshape(-1, 100, 40).astype(np.float32)
M = pickle.load(open('tools/supreme40_model.pkl', 'rb')); P = np.load(f'{C}/fullscan.npz')['full_main']
base = P[0] / M['ma'] + P[1:].mean(0) / M['mc']
zr = lambda a: (a - a.mean(1, keepdims=True)) / (a.std(1, keepdims=True) + 1e-9)
B = zr(base); XZ = zr(X)                                   # per round, per feature
hit = lambda s, ix: (np.argsort(-s, 1, kind='stable')[:, :40] == res[ix, None]).any(1)
out = open(OUT, 'w')
def say(s=''): print(s, flush=True); out.write(s + '\n'); out.flush()
W = (-1, -.5, -.25, .25, .5, 1)
H0, H1, H2, KK = [], [], [], []
say('# 24-chart specialist test' + (' (CODE CHECK inside LEARN only)' if CHECK else '') + '\n')
say('| Set | test rounds | live | S1 | S1 tweak | S2 |\n|---|---|---|---|---|---|')
for k in range(1, 25):
    J = np.where(K == k)[0]; a, b = (int(.6 * len(J)), int(.8 * len(J))) if CHECK else (int(.8 * len(J)), len(J))
    L, T = J[:a], J[a:b]
    h_l = hit(B[L], L).sum(); best = (h_l, None, 0)
    for f in range(40):
        for w in W:
            s = hit(B[L] + w * XZ[L, :, f], L).sum()
            if s > best[0]: best = (s, f, w)
    tw = best if best[0] >= h_l * 1.01 else (h_l, None, 0)
    s1 = B[T] + (tw[2] * XZ[T, :, tw[1]] if tw[1] is not None else 0)
    m = HGB(max_iter=100, learning_rate=.05, max_leaf_nodes=15, min_samples_leaf=200, l2_regularization=1.,
            random_state=0).fit(X[L].reshape(-1, 40), y[L].ravel())
    s2 = B[T] + zr(m.predict_proba(X[T].reshape(-1, 40))[:, 1].reshape(-1, 100)) / 2
    h0, h1, h2 = hit(B[T], T), hit(s1, T), hit(s2, T); H0.append(h0); H1.append(h1); H2.append(h2); KK.append(np.full(len(T), k))
    say(f'| {k:02d} | {len(T)} | {100*h0.mean():.2f}% | {100*h1.mean():.2f}% | {"none" if tw[1] is None else f"f{tw[1]} x {tw[2]}"} | {100*h2.mean():.2f}% |')
H0, H1, H2, KK = map(np.concatenate, (H0, H1, H2, KK))
say(f'| **all** | {len(H0)} | {100*H0.mean():.2f}% | {100*H1.mean():.2f}% | | {100*H2.mean():.2f}% |\n')
for nm, h in (('S1', H1), ('S2', H2)):
    b, c = int((h & ~H0).sum()), int((H0 & ~h).sum()); z = (b - c) / math.sqrt(max(1, b + c))
    worse = sum(h[KK == k].sum() < H0[KK == k].sum() for k in range(1, 25))
    say(f'{nm}: only {nm} {b} / only live {c}, z {z:+.2f}, worse on {worse} of 24 charts -> ' + ('PASS (ask the user before the page changes)' if z >= 2.24 and worse <= 8 else 'FAIL'))
if CHECK: say('\n(code check: learn 0-60%, scored 60-80%; the TEST 20% was not used)')
