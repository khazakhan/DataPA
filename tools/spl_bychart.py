"""Which charts suit SPL?  Model trained on DEV (older 70%) only (spl/spl_model.pkl).  The TEST part (newer 30%) of each chart is split in
two: T1 (older half) chooses charts, T2 (newer half) confirms.  Also a pre-set chart property (spread of the chart's DEV results:
how often its top-10 numbers came) is checked on all TEST rounds.  Output spl/bychart.json + table."""
import os, sys, glob, json, math, pickle, numpy as np
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.argv = ['x']
import importlib.util as u; sp = u.spec_from_file_location('m', 'tools/spl_model.py'); m = u.module_from_spec(sp); sp.loader.exec_module(m)
M = pickle.load(open('spl/spl_model.pkl', 'rb'))['HGB']; R = {}
for f in sorted(glob.glob('spl/charts/dp_*.txt')):
    seq = m.load(f)
    if len(seq) < 300: continue
    cut = 100 + int((len(seq) - 100) * 0.7); mid = cut + (len(seq) - cut) // 2; h1 = n1 = h2 = n2 = 0
    for t, X in m.feats(seq, start=cut):
        if t >= len(seq): break
        ok = int(np.argmax(M.predict_proba(X)[:, 1])) == seq[t]
        if t < mid: h1 += ok; n1 += 1
        else: h2 += ok; n2 += 1
    dev = np.bincount(seq[:cut], minlength=100); top10 = np.sort(dev)[-10:].sum() / cut
    R[os.path.basename(f)[3:-4]] = dict(h1=h1, n1=n1, h2=h2, n2=n2, top10=top10, total=len(seq))
json.dump(R, open('spl/bychart.json', 'w'), indent=0)
z = lambda h, n: (h - 0.01 * n) / math.sqrt(n * 0.0099) if n else 0
names = list(R); r1 = {k: R[k]['h1'] / R[k]['n1'] for k in names}
order = sorted(names, key=lambda k: -r1[k])
for q, grp in (('TOP 20 charts by T1', order[:20]), ('TOP 40 by T1', order[:40]), ('BOTTOM 40 by T1', order[-40:]), ('ALL', names)):
    H = sum(R[k]['h2'] for k in grp); N = sum(R[k]['n2'] for k in grp); print(f'{q:22} confirm on T2: {100*H/N:.3f}% (z {z(H, N):+.1f}, {N} rounds)')
o2 = sorted(names, key=lambda k: -R[k]['top10'])
for q, grp in (('most uneven 40 (DEV)', o2[:40]), ('most even 40 (DEV)', o2[-40:])):
    H = sum(R[k]['h1'] + R[k]['h2'] for k in grp); N = sum(R[k]['n1'] + R[k]['n2'] for k in grp); print(f'{q:22} all TEST: {100*H/N:.3f}% (z {z(H, N):+.1f}, {N} rounds)')
a = np.array([r1[k] for k in names]); b = np.array([R[k]['h2'] / R[k]['n2'] for k in names]); print('chart-level correlation T1 v T2:', round(float(np.corrcoef(a, b)[0, 1]), 3))
