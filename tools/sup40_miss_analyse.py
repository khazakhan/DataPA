"""Analyse ~/.cache/datascinceanal/sup40_oof.pkl (see sup40_miss_study.py): where misses sit, what they are, streaks, per set,
and gap-fill swaps (replace the last 1-2 places of the 40 by another rule's number when it is outside the 40).
Rules are LEARNED on Sets 1-12 and PROVED on Sets 13-24.  Usage: python3 tools/sup40_miss_analyse.py"""
import os, sys, pickle, collections, math, numpy as np
sys.path.insert(0, 'tools'); from ops4 import ops4
Z = pickle.load(open(os.path.expanduser('~/.cache/datascinceanal/sup40_oof.pkl'), 'rb')); P, K, Y, H = Z['P'], Z['k'], Z['res'], Z['H']
REV = np.array([v % 10 * 10 + v // 10 for v in range(100)]); CUT = np.array([(v // 10 + 5) % 10 * 10 + (v % 10 + 5) % 10 for v in range(100)])
N = len(Y); O = np.argsort(-P, axis=1, kind='stable'); RK = np.argmax(O == Y[:, None], axis=1); PS = RK < 40
print(f'SUPREME-40 (fair 4-fold, single model): {100*PS.mean():.2f}% of {N} rounds = {24*PS.mean():.2f} sets/day\n')
print('A. Hit rate per place (chance 1%):'); print('  ' + ' | '.join(f'{a+1}-{b}: {100*np.mean((RK>=a)&(RK<b))/(b-a):.2f}%' for a, b in ((0,10),(10,20),(20,30),(30,40),(40,50),(50,60),(60,80),(80,100))))
info = collections.defaultdict(list); FILL = collections.defaultdict(list)
for i in range(N):
    h = H[i].astype(int); ep = h[-1]; y = Y[i]; top = O[i, :40]; ts = set(top.tolist())
    last = {v: j for j, v in enumerate(h)}; gap = len(h) - last[y] if y in last else 999
    info['gap'].append(gap); info['rev'].append(y == REV[ep]); info['epr'].append(y == ep); info['cut'].append(y == CUT[ep])
    info['dbl'].append(y // 10 == y % 10); info['in7'].append(y in h[-7:])
    fol = collections.Counter(h[j] for j in range(1, len(h)) if h[j - 1] == ep)
    c = {'EP repeat': ep, 'reverse': REV[ep], 'cut': CUT[ep], 'rev-cut': REV[CUT[ep]], 'place 41': O[i, 40],
         'follower top outside': next((v for v, _ in fol.most_common() if v not in ts), None),
         'last-100 top outside': next((int(v) for v in np.argsort(-np.bincount(h[-100:], minlength=100), kind='stable') if v not in ts), None),
         'longest absent': max(range(100), key=lambda v: len(h) - last.get(v, -999))}
    o4 = ops4(list(h))[0]; c['OPS-4 #1 outside'] = next((v for v in o4 if v not in ts), None)
    c['OPS-4 #1-2 outside'] = [v for v in o4 if v not in ts][:2]
    for k, v in c.items(): FILL[k].append(v)
G = np.array(info['gap'])
print('\nB. Result types (share of results | SUPREME-40 pass rate when true):')
for k in ('epr', 'rev', 'cut', 'dbl', 'in7'):
    a = np.array(info[k]); print(f'  {k:4s} {100*a.mean():5.1f}% | pass {100*PS[a].mean():5.1f}%')
print('\nC. By gap since last seen:')
for lo, hi in ((1, 10), (11, 30), (31, 60), (61, 100), (101, 200), (201, 999)):
    s = (G >= lo) & (G <= hi); print(f'  gap {lo:3d}-{hi:3d}: {100*s.mean():5.1f}% of results | pass {100*PS[s].mean():5.1f}%')
print('\nD. Per set pass rate:'); print('  ' + ' '.join(f'S{k:02d} {100*PS[K==k].mean():.1f}' for k in range(1, 25)))
ap = am = np_ = nm = 0
for k in range(1, 25):
    v = PS[K == k]
    for a, b in zip(v, v[1:]):
        if a: ap += b; np_ += 1
        else: am += b; nm += 1
print(f'\nE. Pass after pass {100*ap/np_:.1f}% | after miss {100*am/nm:.1f}%')
L, R = K <= 12, K > 12
print('\nF. One-number swap into place 40 (learn = Sets 1-12, prove = Sets 13-24); rate of the swapped number vs place 40:')
p40 = RK == 39
for k, vals in FILL.items():
    res = []
    for msk in (L, R):
        gain = lost = 0
        for i in np.where(msk)[0]:
            v = vals[i]; v = [v] if not isinstance(v, list) else v; v = [x for x in v if x is not None and x not in O[i, :40]]
            if not v: continue
            gl = Y[i] in v; ls = any(RK[i] == 40 - 1 - j for j in range(len(v)))
            gain += gl and not ls; lost += ls and not gl
        res.append((gain, lost))
    (g1, l1), (g2, l2) = res
    z2 = (g2 - l2) / math.sqrt(max(1, g2 + l2))
    print(f'  {k:22s} learn {g1-l1:+4d} ({g1}/{l1}) | prove {g2-l2:+4d} ({g2}/{l2}) z {z2:+.2f}')
print('\nRule: adopt a swap only if it gains on learn AND proves z >= +2 on 13-24.')
