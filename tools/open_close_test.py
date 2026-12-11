"""OPEN -> CLOSE test (user 2026-12-11): once the OPEN digit is known, how well can the CLOSE be picked?
Walk-forward per set over the last N results; each method only sees results before the round. Top 1/3/5 CLOSE digits.
Methods are chosen on the EARLY half (first 150 rounds) and judged on the LATE half (last 150) so the winner is fair."""
import os, sys, re, numpy as np, collections
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
import importlib.util as _u
_sp = _u.spec_from_file_location('day24', 'tools/day24.py'); d = _u.module_from_spec(_sp); _a = sys.argv; sys.argv = ['x']; _sp.loader.exec_module(d); sys.argv = _a
N = 300; KS = (1, 3, 5)
R = {s: [int(v) for v in d.results(s)] for s in d.SETS}
def rank(sc): return list(np.argsort(-np.asarray(sc) + np.arange(10) * 1e-9))   # ties -> lower digit
def methods(h, o, allh):
    t = np.array(h); O, C = t // 10, t % 10
    m = {}
    m['A plain CLOSE freq (set)'] = np.bincount(C, minlength=10) + 0.0
    m['B CLOSE freq after this OPEN (set)'] = np.bincount(C[O == o], minlength=10) + 1.0
    w = t[-200:]; m['C same, last 200 only'] = np.bincount(w[w // 10 == o] % 10, minlength=10) + 1.0
    m['D CLOSE freq after this OPEN (all sets)'] = np.bincount(allh[allh // 10 == o] % 10, minlength=10) + 1.0
    lc, lo = C[-1], O[-1]
    m['E CLOSE avoids last CLOSE'] = np.bincount(C, minlength=10) - 1e3 * (np.arange(10) == lc)
    m['F CLOSE = last CLOSE ±1 / cut'] = np.isin(np.arange(10), [(lc+1)%10, (lc-1)%10, (lc+5)%10]) * 1.0 + 1e-3*np.bincount(C, minlength=10)
    m['G CLOSE = OPEN ±1 / cut / same'] = np.isin(np.arange(10), [o, (o+1)%10, (o-1)%10, (o+5)%10]) * 1.0 + 1e-3*np.bincount(C, minlength=10)
    nx = collections.Counter(C[1:][C[:-1] == lc]); m['H CLOSE after last CLOSE (transition)'] = np.array([nx[k] for k in range(10)]) + 1.0
    m['I B + D mix'] = m['B CLOSE freq after this OPEN (set)'] / m['B CLOSE freq after this OPEN (set)'].sum() + m['D CLOSE freq after this OPEN (all sets)'] / m['D CLOSE freq after this OPEN (all sets)'].sum()
    return m
hits = collections.defaultdict(lambda: np.zeros((2, len(KS)))); cnt = np.zeros(2)
for s in d.SETS:
    r = R[s]
    if len(r) < N + 300: continue
    for i in range(len(r) - N, len(r)):
        half = int(i >= len(r) - N // 2); v = r[i]; o, c = v // 10, v % 10
        allh = np.array([x for t2 in d.SETS for x in R[t2][:max(0, len(R[t2]) - (len(r) - i))]])
        cnt[half] += 1
        for name, sc in methods(r[:i], o, allh).items():
            rk = rank(sc)
            for j, k in enumerate(KS): hits[name][half, j] += c in rk[:k]
out = ['# OPEN -> CLOSE test (CLOSE picked after the OPEN digit is known)', '',
       f'Sets used: {sum(1 for s in d.SETS if len(R[s]) >= N+300)}, last {N} results each. Early half = {int(cnt[0])} rounds, late half = {int(cnt[1])} rounds.', '',
       '| Method | early top1 | early top3 | early top5 | **late top1** | **late top3** | **late top5** |', '|---|---|---|---|---|---|---|']
for name, h in hits.items():
    e = h[0] / cnt[0] * 100; l = h[1] / cnt[1] * 100
    out.append(f'| {name} | {e[0]:.1f}% | {e[1]:.1f}% | {e[2]:.1f}% | {l[0]:.1f}% | {l[1]:.1f}% | {l[2]:.1f}% |')
out.append('| *chance* | 10% | 30% | 50% | 10% | 30% | 50% |')
best = max(hits, key=lambda n: hits[n][0].sum()); bl = hits[best][1] / cnt[1] * 100
se = [np.sqrt(p * (1 - p) / cnt[1]) * 100 for p in (.1, .3, .5)]
out += ['', f'Best on EARLY half: **{best}** -> LATE (fair): top1 {bl[0]:.1f}% (chance 10 ± {se[0]:.1f}), top3 {bl[1]:.1f}% (30 ± {se[1]:.1f}), top5 {bl[2]:.1f}% (50 ± {se[2]:.1f}).']
open('spl/open_close_test.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
