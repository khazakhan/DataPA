"""Fair 'best of best' test for any chosen charts (user 2026-12-08: mangalgames + all Mangal + all Mahadevi).
Model trained on every dpbossss / tara567 / dpboss220patti / mangalgames chart, with the newest K results of each TESTED chart
held out; those K are replayed like live (40 numbers and 4 numbers).  Best-of-best check: charts chosen on held-out rounds
1..K/2, judged on the unseen K/2+1..K.  Writes spl/chart_pick_test.json.  Usage: python3 tools/chart_pick_test.py K chart [chart ...]"""
import os, sys, glob, json, math, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from spl_model import feats, load
from sklearn.ensemble import HistGradientBoostingClassifier
K = int(sys.argv[1]); TC = sys.argv[2:]
def copied(seq):
    seen = set(); d = 0
    for i in range(len(seq) - 6):
        w = tuple(seq[i:i + 7]); d += w in seen; seen.add(w)
    return d > 0
rng = np.random.default_rng(7); Xd, yd, TEST = [], [], {}
ALL = sorted(set(glob.glob('spl/charts/dp_*.txt') + glob.glob('spl/charts/tr_*.txt') + glob.glob('spl/charts/p2_*.txt') + glob.glob('spl/charts/mg_*.txt')))
for f in ALL:
    c = os.path.basename(f)[:-4]; seq = load(f)
    if len(seq) < 300 or copied(seq): continue
    test = c in TC; cut = len(seq) - K if test else len(seq)
    if test: TEST[c] = []
    for t, X in feats(seq):
        if t >= len(seq): break
        if t < cut:
            if rng.random() < (0.5 if not c.startswith('dp_') else 0.15): Xd.append(X); yd.append(np.arange(100) == seq[t])
        else: TEST[c].append((X, seq[t]))
print('tested', len(TEST), 'of', len(TC), [c for c in TC if c not in TEST], flush=True)
m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=500, random_state=1).fit(np.vstack(Xd), np.concatenate(yd))
H = {}
for c, R in TEST.items():
    H[c] = {'h40': [], 'h4': []}
    for X, y in R:
        o = np.argsort(-m.predict_proba(X)[:, 1]); H[c]['h40'].append(int(y in o[:40])); H[c]['h4'].append(int(y in o[:4]))
json.dump({'K': K, 'hits': H}, open('spl/chart_pick_test.json', 'w'))
hf = K // 2; n = sum(len(v['h40']) for v in H.values())
for key, p in (('h40', .4), ('h4', .04)):
    h = sum(sum(v[key]) for v in H.values()); print(f'ALL tested, size {40 if key == "h40" else 4}: {100*h/n:.2f}% (chance {100*p:.0f}%, z {(h/n-p)/math.sqrt(p*(1-p)/n):+.1f})')
print(f'\n| chart | size 40 all {K} | first {hf} | last {K-hf} | size 4 |\n|---|---|---|---|---|')
for c, v in sorted(H.items(), key=lambda x: -sum(x[1]['h40'])):
    a = v['h40']; print(f"| {c} | {100*sum(a)/len(a):.1f}% | {100*sum(a[:hf])/hf:.1f}% | {100*sum(a[hf:])/(len(a)-hf):.1f}% | {100*sum(v['h4'])/len(a):.1f}% |")
S = sorted(H, key=lambda c: -sum(H[c]['h40'][:hf]))
print('\nBest of best (chosen on first half, judged on unseen second half):')
for N in (1, 3, 5):
    a = sum(sum(H[c]['h40'][:hf]) for c in S[:N]) / (N * hf); b = sum(sum(H[c]['h40'][hf:]) for c in S[:N]) / sum(len(H[c]['h40']) - hf for c in S[:N])
    print(f'  top {N}: looked {100*a:.1f}% -> unseen {100*b:.1f}%   ({", ".join(S[:N])})')
