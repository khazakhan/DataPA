"""SPECIAL SET TARA DP: OCJP script (walk-forward replay, holdout_sets/sptd_<c>_r12.jsonl) vs the learned model, sizes
4/8/12/16/20/40, on the SAME held-out rounds (last 150 of each chart).  Model retrained WITHOUT those rounds (fair).
OCJP size 4 = its FINAL 4; other sizes = top N of its full order (rank_all).  Usage: python3 tools/sptd_ocjp_compare.py"""
import os, sys, glob, json, math, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from spl_model import feats, load
from sklearn.ensemble import HistGradientBoostingClassifier
C = ['p2_main-matka-day', 'tr_kamal-night', 'p2_big-bazar', 'tr_andhra-morning', 'tr_andhra-day', 'tr_andhra-night']; K = 150
SZ = (4, 8, 12, 16, 20, 40)
def copied(seq):
    seen = set(); d = 0
    for i in range(len(seq) - 6):
        w = tuple(seq[i:i + 7]); d += w in seen; seen.add(w)
    return d > 0
rng = np.random.default_rng(7); Xd, yd = [], []
for f in sorted(glob.glob('spl/charts/dp_*.txt')) + sorted(glob.glob('spl/charts/tr_*.txt') + glob.glob('spl/charts/p2_*.txt')):
    seq = load(f); new = not os.path.basename(f).startswith('dp_')
    if len(seq) < 300 or copied(seq): continue
    cut = len(seq) - K if new else len(seq)
    for t, X in feats(seq):
        if t >= cut: break
        if rng.random() < (0.5 if new else 0.15): Xd.append(X); yd.append(np.arange(100) == seq[t])
m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=500, random_state=1).fit(np.vstack(Xd), np.concatenate(yd))
tot = {(w, n): 0 for w in ('ocjp', 'model') for n in SZ}; N = 0; per = {}
for c in C:
    tok = [l.strip() for l in open(f'spl/charts/{c}.txt') if l.strip()]; seq = [int(v) for v in tok if v.isdigit()]
    R = [json.loads(l) for l in open(f'holdout_sets/sptd_{c}_r12.jsonl')]
    R = [r for r in R if r.get('result') is not None and r.get('final4') and r.get('rank_all')]
    want = {sum(v.isdigit() for v in tok[:r['pos']]): r for r in R}; per[c] = {k: 0 for k in tot}; n = 0
    for t, X in feats(seq):
        if t not in want or t >= len(seq): continue
        r = want[t]; y = seq[t]; assert y == int(r['result']), (c, t, y, r['result'])
        o = np.argsort(-m.predict_proba(X)[:, 1]); ra = [int(v) for v in r['rank_all']]
        for s in SZ:
            oc = [int(v) for v in r['final4']] if s == 4 else ra[:s]
            for w, L in (('ocjp', oc), ('model', list(o[:s]))):
                h = y in L; tot[(w, s)] += h; per[c][(w, s)] += h
        n += 1
    per[c]['n'] = n; N += n
print(f'### OCJP vs model, same {N} held-out rounds (6 charts x ~150)\n\n| size | chance | OCJP | z | model | z |\n|---|---|---|---|---|---|')
for s in SZ:
    p = s / 100; z = lambda h: (h / N - p) / math.sqrt(p * (1 - p) / N)
    print(f"| {s} | {s}% | {100*tot[('ocjp',s)]/N:.2f}% | {z(tot[('ocjp',s)]):+.1f} | {100*tot[('model',s)]/N:.2f}% | {z(tot[('model',s)]):+.1f} |")
print('\n### Per chart (hits of n): OCJP / model\n\n| chart | n | ' + ' | '.join(f'size {s}' for s in SZ) + ' |\n|---|---|' + '---|' * len(SZ))
for c in C: print(f"| {c} | {per[c]['n']} | " + ' | '.join(f"{per[c][('ocjp',s)]} / {per[c][('model',s)]}" for s in SZ) + ' |')
