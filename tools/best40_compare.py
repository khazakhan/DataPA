"""BEST 40 head-to-head (user 2026-11-29: 'from all 3 vote-40, Fire-Flame-From-40, and Supreme-40, give me hits
per day across 24, and decide which one is best of best').  Every round of all 24 sets; SUPREME scored by
models that never saw the set (4 folds of 6 sets).  Day 1 = last result of every set.
Reports: last 10 days one by one, averages over last 10/30/100/200/all 846 days, days 12+/15+/18+,
day-by-day head-to-head wins, paired round test.  Usage: python3 tools/best40_compare.py <f4deep.pkl> <sup.npz>"""
import sys, pickle, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
D = pickle.load(open(sys.argv[1], 'rb')); Z = np.load(sys.argv[2]); X, y, K = Z['X'], Z['y'], Z['k']
n = len(D); rk = np.array([d['k'] for d in D]); P = np.zeros((n, 100), np.float32)
for q in range(4):
    te = list(range(6 * q + 1, 6 * q + 7)); tr = ~np.isin(K, te)
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=2000,
                                       l2_regularization=1.0, early_stopping=True, validation_fraction=0.15, random_state=0).fit(X[tr], y[tr])
    ri = np.where(np.isin(rk, te))[0]; P[ri] = m.predict_proba(X[np.isin(K, te)])[:, 1].reshape(-1, 100)
res = np.array([d['res'] for d in D]); idx = np.arange(n)
G = np.zeros((n, 100), bool); VO = np.zeros((n, 100), bool)
for i, d in enumerate(D):
    G[i, [t * 10 + u for t in d['o'][:8] for u in d['c'][:5]]] = True; VO[i, d['pool'][:40]] = True
B = {'VOTE 40': VO[idx, res], '🔥 FFF-40': G[idx, res],
     '🏆 SUPREME-40': (np.argsort(-P, axis=1, kind='stable')[:, :40] == res[:, None]).any(1)}
by = {k: np.where(rk == k)[0] for k in range(1, 25)}; ND = min(len(v) for v in by.values())
DAY = {nm: np.array([sum(int(h[by[k][-b]]) for k in by) for b in range(1, ND + 1)]) for nm, h in B.items()}
names = list(B)
print(f'Rounds {n}; 24 sets; days with all 24 sets: {ND} (Day 1 = last result)\n')
print('### Last 10 days, sets passing of 24\n\n| Day | ' + ' | '.join(names) + ' | best |\n|---|' + '---|' * (len(names) + 1))
for b in range(10):
    v = [DAY[nm][b] for nm in names]; mx = max(v)
    print(f'| Day {b+1} | ' + ' | '.join(f'**{x}**' if x == mx else str(x) for x in v) + ' | ' + ' + '.join(nm for nm, x in zip(names, v) if x == mx) + ' |')
print('| **Total 10 days** | ' + ' | '.join(f'{DAY[nm][:10].sum()}/240' for nm in names) + ' | |\n')
print('### Average sets per day (of 24)\n\n| Window | ' + ' | '.join(names) + ' |\n|---|' + '---|' * len(names))
for W in (10, 30, 100, 200, ND):
    print(f'| last {W} days | ' + ' | '.join(f'{DAY[nm][:W].mean():.2f}' for nm in names) + ' |')
print('| every round (rate) | ' + ' | '.join(f'{100*B[nm].mean():.2f}%' for nm in names) + ' |')
for t in (12, 15, 18):
    print(f'| days {t}+ of {ND} | ' + ' | '.join(str((DAY[nm] >= t).sum()) for nm in names) + ' |')
print('| best day | ' + ' | '.join(str(DAY[nm].max()) for nm in names) + ' |')
print('| worst day | ' + ' | '.join(str(DAY[nm].min()) for nm in names) + ' |\n')
print('### Head-to-head, day by day (all days)\n')
for i in range(3):
    for j in range(i + 1, 3):
        a, b = DAY[names[i]], DAY[names[j]]; ha, hb = B[names[i]], B[names[j]]
        oa, ob = int((ha & ~hb).sum()), int((hb & ~ha).sum()); z = (oa - ob) / np.sqrt(oa + ob)
        print(f'- {names[i]} vs {names[j]}: days won {(a>b).sum()} / tied {(a==b).sum()} / lost {(a<b).sum()}; '
              f'rounds only-{names[i]} {oa} vs only-{names[j]} {ob}, z = {z:+.2f}')
print('\nChance for 40 numbers: 40% per round = 9.6 sets/day.')
