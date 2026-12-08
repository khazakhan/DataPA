"""SPECIAL SET TARA DP (user 2026-12-08): tara567 (tr_) + dpboss220patti (p2_) charts, size 4.  FAIR test:
the last K results of every new chart are held out; model trained on dpbossss charts + the older part of the new charts.
Each held-out round: 4 numbers from earlier results only, by 5 methods (model, most frequent, last-100 frequent, follower, OPS-4).
'Best of best': chart+method combos chosen on the FIRST half of the held-out rounds, then judged on the SECOND half (unseen).
Chance = 4%.  Writes spl/sptd_test.json + prints the table.  Usage: python3 tools/sptd_test.py [K] [SIZE]"""
import os, sys, glob, json, math, collections, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from spl_model import feats, load
from ops4 import ops4
from sklearn.ensemble import HistGradientBoostingClassifier
K = int(sys.argv[1]) if len(sys.argv) > 1 else 150
N = int(sys.argv[2]) if len(sys.argv) > 2 else 4; P0 = N / 100
def copied(seq):
    seen = set(); d = 0
    for i in range(len(seq) - 6):
        w = tuple(seq[i:i + 7]); d += w in seen; seen.add(w)
    return d > 0
rng = np.random.default_rng(7); Xd, yd, TEST, skipped = [], [], {}, []
for f in sorted(glob.glob('spl/charts/dp_*.txt')):
    seq = load(f)
    if len(seq) < 300 or copied(seq): continue
    for t, X in feats(seq):
        if t >= len(seq): break
        if rng.random() < 0.15: Xd.append(X); yd.append(np.arange(100) == seq[t])
NEW = sorted(glob.glob('spl/charts/tr_*.txt') + glob.glob('spl/charts/p2_*.txt'))
for f in NEW:
    c = os.path.basename(f)[:-4]; seq = load(f)
    if len(seq) < K + 200: skipped.append(c + ' (short)'); continue
    if copied(seq): skipped.append(c + ' (copied)'); continue
    cut = len(seq) - K; TEST[c] = []
    for t, X in feats(seq):
        if t >= len(seq): break
        if t < cut:
            if rng.random() < 0.5: Xd.append(X); yd.append(np.arange(100) == seq[t])
        else:
            h = seq[:t]; tr = collections.Counter(h[j] for j in range(1, t) if h[j - 1] == h[-1])
            fq = np.bincount(h, minlength=100); f100 = np.bincount(h[-100:], minlength=100)
            fo = [v for v, _ in tr.most_common(N)]; fo += [int(v) for v in np.argsort(-fq, kind='stable') if v not in fo][:N - len(fo)]
            TEST[c].append((X, seq[t], {'freq': [int(v) for v in np.argsort(-fq, kind='stable')[:N]],
                                        'last100': [int(v) for v in np.argsort(-(f100 + fq * 1e-4), kind='stable')[:N]],
                                        'follower': fo, 'ops4': ops4(h)[0] if N == 4 else []}))
print('charts tested', len(TEST), 'skipped', skipped, flush=True)
m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=500, random_state=1).fit(np.vstack(Xd), np.concatenate(yd))
M = ('model', 'freq', 'last100', 'follower') + (('ops4',) if N == 4 else ()); H = {}
for c, rounds in TEST.items():
    H[c] = {k: [] for k in M}
    for X, y, P in rounds:
        P['model'] = [int(v) for v in np.argsort(-m.predict_proba(X)[:, 1])[:N]]
        for k in M: H[c][k].append(int(y in P[k]))
json.dump({'K': K, 'hits': H, 'skipped': skipped}, open(f'spl/sptd_test_{N}.json', 'w'))
z = lambda h, n: (h / n - P0) / math.sqrt(P0 * (1 - P0) / n)
print(f'\n### Size {N}, all {len(H)} charts, last {K} results each (chance {N}%)\n\n| method | hits | rounds | rate | z |\n|---|---|---|---|---|')
for k in M:
    h = sum(sum(H[c][k]) for c in H); n = sum(len(H[c][k]) for c in H); print(f'| {k} | {h} | {n} | {100*h/n:.2f}% | {z(h,n):+.1f} |')
half = K // 2; combos = [(sum(H[c][k][:half]) / half, c, k) for c in H for k in M]; combos.sort(reverse=True)
print(f'\n### Best of best: chosen on held-out rounds 1-{half}, judged on unseen rounds {half+1}-{K}\n\n| top N combos | chosen-half rate | UNSEEN-half rate | z |\n|---|---|---|---|')
for N in (1, 3, 5, 10, 20):
    sel = combos[:N]; a = sum(r for r, *_ in sel) / N; h = sum(sum(H[c][k][half:]) for _, c, k in sel); n = N * (K - half)
    print(f'| {N} | {100*a:.1f}% | {100*h/n:.2f}% | {z(h,n):+.1f} |')
print('\nTop 10 combos (chart, method, chosen-half %, unseen-half %):')
for r, c, k in combos[:10]: print(f'  {c:28s} {k:9s} {100*r:5.1f}%  ->  {100*sum(H[c][k][half:])/(K-half):5.1f}%')
