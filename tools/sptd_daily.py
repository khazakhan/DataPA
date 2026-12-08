"""SPECIAL SET TARA DP daily list (user 2026-12-08): 4 numbers for every tara567 (tr_) and dpboss220patti (p2_) chart.
Method = learned scorer top 4 (the only method with a fair edge: 4.46% vs 4% chance on 8,850 held-out rounds, z +2.2;
'best of best' chart picking FAILED the unseen check, so every chart is listed, none is promised).
Usage: python3 tools/sptd_daily.py [--fetch] [--train]"""
import os, sys, glob, json, pickle, datetime, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from spl_model import feats, load
def copied(seq):
    seen = set(); d = 0
    for i in range(len(seq) - 6):
        w = tuple(seq[i:i + 7]); d += w in seen; seen.add(w)
    return d > 0
MP = 'spl/sptd_model.pkl'
if '--fetch' in sys.argv: os.system('python3 tools/sptd_fetch.py all > spl/sptd_fetch.log 2>&1')
if '--train' in sys.argv or not os.path.exists(MP):
    from sklearn.ensemble import HistGradientBoostingClassifier
    rng = np.random.default_rng(7); Xd, yd = [], []
    for f in sorted(glob.glob('spl/charts/dp_*.txt')) + sorted(glob.glob('spl/charts/tr_*.txt') + glob.glob('spl/charts/p2_*.txt')):
        seq = load(f); new = not os.path.basename(f).startswith('dp_')
        if len(seq) < 300 or copied(seq): continue
        for t, X in feats(seq):
            if t >= len(seq): break
            if rng.random() < (0.5 if new else 0.15): Xd.append(X); yd.append(np.arange(100) == seq[t])
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=500, random_state=1).fit(np.vstack(Xd), np.concatenate(yd))
    pickle.dump(m, open(MP, 'wb'))
m = pickle.load(open(MP, 'rb')); day = datetime.date.today().isoformat(); out = {}
for f in sorted(glob.glob('spl/charts/tr_*.txt') + glob.glob('spl/charts/p2_*.txt')):
    c = os.path.basename(f)[:-4]; seq = load(f)
    if len(seq) < 300 or copied(seq): continue
    X = None
    for t, X in feats(seq): pass
    out[c] = {'last': seq[-1], 'n': len(seq), 'four': [int(v) for v in np.argsort(-m.predict_proba(X)[:, 1])[:4]]}
os.makedirs('spl/sptd', exist_ok=True); json.dump(out, open(f'spl/sptd/{day}.json', 'w'), indent=1)
print(f'SPECIAL SET TARA DP - {day} - 4 numbers per chart (fair test 4.46% vs 4% chance; no chart is sure)')
for c, r in out.items():
    print(f"  {('Tara567 ' if c.startswith('tr_') else 'DP220   ') + c[3:].replace('-', ' ').title():34s} last {r['last']:02d}  ->  " + '  '.join(f'{v:02d}' for v in r['four']))
