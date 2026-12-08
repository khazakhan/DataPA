"""Group re-weight test for SUPREME-40 (2026-12-08 miss study): does the model under-rate whole groups of numbers?
Groups = gap band since last seen x (double / EP-repeat / reverse / cut / in last 7).  Factor per group = real hits / predicted
sum, LEARNED on Sets 1-12 only; scores x factor, re-rank, PROVE on Sets 13-24 (paired z vs plain).  Usage: python3 tools/sup40_calib_test.py"""
import os, pickle, math, numpy as np
Z = pickle.load(open(os.path.expanduser('~/.cache/datascinceanal/sup40_oof.pkl'), 'rb')); P, K, Y, H = Z['P'], Z['k'], Z['res'], Z['H']
REV = np.array([v % 10 * 10 + v // 10 for v in range(100)]); CUT = np.array([(v // 10 + 5) % 10 * 10 + (v % 10 + 5) % 10 for v in range(100)])
N = len(Y); B = np.array([1, 11, 31, 61, 101, 201, 10**6]); V = np.arange(100); G = np.zeros((N, 100), np.int8)
for i in range(N):
    h = H[i].astype(int); ep = h[-1]; last = np.full(100, -10**6); last[h] = np.arange(len(h))  # last index of each value
    for j, v in enumerate(h): last[v] = j
    gap = len(h) - last; gb = np.minimum(np.searchsorted(B, gap, side="right") - 1, 5)
    t = np.where(V == ep, 1, np.where(V == REV[ep], 2, np.where(V == CUT[ep], 3, np.where(V // 10 == V % 10, 4, 0))))
    G[i] = gb * 5 + t
L, R = K <= 12, K > 12; ng = 6 * 5
hit = np.bincount(G[L][np.arange(L.sum()), Y[L]], minlength=ng); pr = np.bincount(G[L].ravel(), weights=P[L].ravel(), minlength=ng)
F = np.where(pr > 0, (hit + 5) / (pr + 5), 1.0)
for shrink in (1.0, 0.5):
    f = F ** shrink; Q = P * f[G]
    for nm, msk in (('learn 1-12', L), ('prove 13-24', R)):
        a = (np.argsort(-P[msk], axis=1, kind='stable')[:, :40] == Y[msk, None]).any(1)
        b = (np.argsort(-Q[msk], axis=1, kind='stable')[:, :40] == Y[msk, None]).any(1)
        up, dn = int((b & ~a).sum()), int((a & ~b).sum())
        print(f'shrink {shrink}: {nm}: plain {100*a.mean():.2f}% -> re-weighted {100*b.mean():.2f}%  (+{up} -{dn}, z {(up-dn)/math.sqrt(max(1,up+dn)):+.2f})')
print('\nLargest learned factors (group: gap band x type):')
tn = ['plain', 'EP repeat', 'reverse', 'cut', 'double']; bn = ['1-10', '11-30', '31-60', '61-100', '101-200', '201+']
for g in np.argsort(-np.abs(np.log(F)))[:8]: print(f'  gap {bn[g//5]:7s} {tn[g%5]:9s} x{F[g]:.2f}  (hits {hit[g]}, predicted {pr[g]:.0f})')
