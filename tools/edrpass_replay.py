"""FAIR re-check of EDRPASS / SPL (user 2026-12-08: EDRPASS live 20 of 63, below the tested ~50%).
Model trained WITHOUT the last K results of every chart (and without charts whose history has copied blocks), then the last K
results of each chart are replayed exactly like live: top-40 list and top-1 pick made from earlier results only.
Reports the honest pass rate for all charts, the EDRPASS 20, and the most-frequent-40 yardstick.  Usage: python3 tools/edrpass_replay.py [K]"""
import os, sys, glob, json, math, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from spl_model import feats, load
from sklearn.ensemble import HistGradientBoostingClassifier
K = int(sys.argv[1]) if len(sys.argv) > 1 else 60
def copied(seq):
    seen = set(); d = 0
    for i in range(len(seq) - 6):
        w = tuple(seq[i:i + 7]); d += w in seen; seen.add(w)
    return d / max(1, len(seq) - 6) > 0.01
rng = np.random.default_rng(7); Xd, yd, TEST = [], [], {}; skipped = []
for f in sorted(glob.glob('spl/charts/dp_*.txt')):
    c = os.path.basename(f)[3:-4]; seq = load(f)
    if len(seq) < 300: continue
    if copied(seq): skipped.append(c); continue
    cut = len(seq) - K; TEST[c] = []
    for t, X in feats(seq):
        if t >= len(seq): break
        if t < cut:
            if rng.random() < 0.25: Xd.append(X); yd.append(np.arange(100) == seq[t])
        else:
            fr = [int(v) for v in np.argsort(-np.bincount(seq[:t], minlength=100), kind='stable')[:40]]
            TEST[c].append((X, seq[t], fr))
print('charts', len(TEST), 'skipped (copied history):', skipped, flush=True)
m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=500, random_state=1).fit(np.vstack(Xd), np.concatenate(yd))
E = json.load(open('spl/edrpass_list.json'))['edrpass'][:20]; out = {}
for c, rounds in TEST.items():
    h40 = h1 = f40 = 0; sq = []
    for X, y, fr in rounds:
        o = np.argsort(-m.predict_proba(X)[:, 1]); h40 += y in o[:40]; h1 += o[0] == y; f40 += y in fr; sq.append(int(y in o[:40]))
    out[c] = [int(h40), int(h1), int(f40), len(rounds), sq]   # sq = per-round 40-list hits, oldest first (halves check)
json.dump(out, open('spl/replay.json', 'w'), indent=0)
def line(tag, cs):
    a = [out[c] for c in cs if c in out]; n = sum(x[3] for x in a)
    if not n: return
    p40 = sum(x[0] for x in a) / n; z = (p40 - 0.4) / math.sqrt(0.24 / n)
    print(f'{tag:28s} rounds {n:6d} | model 40: {100*p40:5.1f}% (z {z:+.1f} vs 40%) | most-frequent 40: {100*sum(x[2] for x in a)/n:5.1f}% | SPL top-1: {100*sum(x[1] for x in a)/n:4.2f}% (1% chance)')
line('ALL charts', list(out)); line('EDRPASS 20 (as chosen)', E); line('EDRPASS 20 minus copied', [c for c in E if c not in skipped])
