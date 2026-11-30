"""Standard randomness tests on the 24 sets (study 2026-11-30, 'number prediction ... standard logic').
Per set: chi-square uniformity of numbers (100 cells), tens (10), units (10); chi-square independence of
consecutive tens and of consecutive units (10x10 transition table); lag-1 repeat rate vs 1%; runs test on
'number above 49 or not'.  p-values: small (< 0.01) = evidence the set is NOT pure chance on that test.
Usage: python3 tools/randomness_tests.py"""
import sys, numpy as np
from scipy.stats import chisquare, chi2_contingency, norm
sys.path.insert(0, 'tools'); from openclose_study import seq_of
rows = []; allp = []
for k in range(1, 25):
    h = np.array([v for v in seq_of(k) if v is not None]); n = len(h)
    p_num = chisquare(np.bincount(h, minlength=100)).pvalue
    p_t = chisquare(np.bincount(h // 10, minlength=10)).pvalue; p_u = chisquare(np.bincount(h % 10, minlength=10)).pvalue
    Tt = np.zeros((10, 10)); Tu = np.zeros((10, 10))
    np.add.at(Tt, (h[:-1] // 10, h[1:] // 10), 1); np.add.at(Tu, (h[:-1] % 10, h[1:] % 10), 1)
    p_tt = chi2_contingency(Tt)[1]; p_uu = chi2_contingency(Tu)[1]
    rep = (h[1:] == h[:-1]).mean()
    b = h > 49; r = 1 + (b[1:] != b[:-1]).sum(); n1 = b.sum(); n0 = n - n1
    mu = 2 * n1 * n0 / n + 1; var = 2 * n1 * n0 * (2 * n1 * n0 - n) / (n * n * (n - 1)); p_run = 2 * norm.sf(abs((r - mu) / np.sqrt(var)))
    ps = [p_num, p_t, p_u, p_tt, p_uu, p_run]; allp += ps
    rows.append(f'| {k:02d} | {n} | ' + ' | '.join(f'{"**" if p < 0.01 else ""}{p:.3f}{"**" if p < 0.01 else ""}' for p in ps) + f' | {100*rep:.2f}% |')
print('| Set | results | numbers uniform | tens uniform | units uniform | tens->next tens independent | units->next units independent | runs (high/low) | repeat rate (chance 1%) |\n|---|---|---|---|---|---|---|---|---|')
print('\n'.join(rows))
allp = np.array(allp)
print(f'\n{len(allp)} tests: {(allp < 0.01).sum()} below 0.01 (chance alone expects {0.01*len(allp):.1f}), {(allp < 0.05).sum()} below 0.05 (chance expects {0.05*len(allp):.1f}).')
