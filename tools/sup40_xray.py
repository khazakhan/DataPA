"""SUPREME-40 X-ray (user 2026-11-30 'like human body scan, skeleton view').  Uses the team's out-of-fold scores
(every set unseen) + one fold model for the organ (feature-group) scan.
Usage: python3 tools/sup40_xray.py <f4deep.pkl> <sup.npz> <extra.npz> <oofAC.npy>"""
import sys, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
sys.path.insert(0, 'tools'); from openclose_study import seq_of
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); K, y = Z['k'], Z['y']
X = np.hstack([Z['X'], np.load(sys.argv[3])['E']]); P = np.load(sys.argv[4])
n = len(D); rk = np.array([d['k'] for d in D]); res = np.array([d['res'] for d in D]); ep = np.array([d['ep'] for d in D])
R = np.argsort(np.argsort(-P, axis=1, kind='stable'), axis=1); rr = R[np.arange(n), res]; hit = rr < 40
print(f'## 1. Rank bands (chance 5 per 100 for a band of 5)\n\n| ranks | results caught | per number | vs chance |\n|---|---|---|---|')
for a in list(range(0, 40, 5)) + [40, 60, 80]:
    b = a + 5 if a < 40 else a + 20; s = ((rr >= a) & (rr < b)).mean()
    print(f'| {a+1}-{b} | {100*s:.2f}% | {100*s/(b-a):.3f}% | {s/((b-a)/100):.2f}x |')
print('\n## 2. Per set (randomness: tests below p 0.01 of 6, from tools/randomness_tests.py)\n\n| set | rate | edge vs 40% | results |\n|---|---|---|---|')
for k in range(1, 25):
    m = rk == k; print(f'| {k:02d} | {100*hit[m].mean():.1f}% | {100*(hit[m].mean()-0.4):+.1f} | {m.sum()} |')
pos = np.zeros(n)
for k in range(1, 25): ix = np.where(rk == k)[0]; pos[ix] = np.arange(len(ix)) + 50
rate = np.array([d['rate'] for d in D])
print('\n## 3. Conditions\n\n| condition | group | rounds | SUPREME-40 rate |\n|---|---|---|---|')
for nm, v, cuts in (('history length (results before)', pos, [50, 300, 1000, 2000, 99999]), ('chart repeat rate', rate, [0, 0.005, 0.01, 0.015, 1])):
    for a, b in zip(cuts[:-1], cuts[1:]):
        m = (v >= a) & (v < b); print(f'| {nm} | {a}-{b} | {m.sum()} | {100*hit[m].mean():.1f}% |')
td = (res // 10 - ep // 10) % 10; ud = (res % 10 - ep % 10) % 10
for nm, m in (('result = EP repeat', res == ep), ('same tens as EP', (td == 0) & (res != ep)), ('same units as EP', (ud == 0) & (res != ep)),
              ('cut tens (tens +5)', td == 5), ('other', (td != 0) & (ud != 0) & (td != 5))):
    print(f'| step EP -> result | {nm} | {m.sum()} ({100*m.mean():.1f}%) | {100*hit[m].mean():.1f}% |')
print('\n## 4. Organs: drop in top-40 rate when one feature group is shuffled (fold model trained on Sets 7-24, tested on Sets 1-6)')
G = {'vote / re-rank / NEW F4 / grid places': [0, 1, 2, 3], 'OPEN / CLOSE place': [4, 5], 'gap': [6], 'counts 10-300': [7, 8, 9, 10],
     'EP / ROOT followers': [11, 12], 'EP / ROOT ops (tens/units step)': [13, 14, 15, 16], 'is EP / ROOT / reverse / cut / double': [17, 18, 19, 20, 22],
     'repeat rate': [21], 'NEW op frequency (own history)': [23, 24, 25, 26, 27], 'NEW lag-2': [28, 29], 'NEW same column': [30, 31, 32, 33],
     'NEW tens/units gap + count': [34, 35, 36, 37], 'NEW family count': [38, 39]}
tr = ~np.isin(K, range(1, 7)); m = HGB(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000, l2_regularization=1.0,
                                     early_stopping=True, validation_fraction=0.15, random_state=0).fit(X[tr], y[tr])
ri = np.where(rk <= 6)[0][::3]; Xt = X.reshape(n, 100, -1)[ri]; rs = res[ri]; rng = np.random.default_rng(0)
top = lambda A: (np.argsort(-m.predict_proba(A.reshape(-1, A.shape[2]))[:, 1].reshape(-1, 100), axis=1, kind='stable')[:, :40] == rs[:, None]).any(1).mean()
base = top(Xt); print(f'\nbaseline on {len(ri)} rounds: {100*base:.2f}%\n\n| organ (feature group) | rate when shuffled | loss |\n|---|---|---|')
out = []
for g, c in G.items():
    A = Xt.copy(); perm = rng.permutation(len(ri)); A[:, :, c] = A[perm][:, :, c]; out.append((g, top(A)))
for g, v in sorted(out, key=lambda x: x[1]): print(f'| {g} | {100*v:.2f}% | {100*(base-v):+.2f} |')
pr = np.sort(P, axis=1)[:, ::-1]
print('\n## 5. Calibration: SUPREME-40 rate by how strong the top-40 score is that round\n\n| round strength (share of total score in top 40) | rounds | rate |\n|---|---|---|')
share = pr[:, :40].sum(1) / pr.sum(1); qs = np.quantile(share, [0, .2, .4, .6, .8, 1])
for a, b in zip(qs[:-1], qs[1:]):
    mm = (share >= a) & (share <= b); print(f'| {a:.3f}-{b:.3f} | {mm.sum()} | {100*hit[mm].mean():.1f}% |')
print('\n## 6. Missed results: rank bands of the miss vs chance (from 1); done in section 1 (ranks 41-100).')
