"""2026-12-01 checks of SUPREME-40: (1) live model on Sets 27-29 (never in its training), (2) 24-set rate by structured
vs chance-like sets, (3) multiple-testing correction.  Usage: sup40_newset_audit.py <new.npz from sup40_moredata.py>"""
import sys, pickle, re, math, numpy as np
Z = np.load(sys.argv[1]); X, y, k = Z['X'], Z['y'], Z['k']
M = pickle.load(open('tools/supreme40_model.pkl', 'rb'))
p = M['A'].predict_proba(X)[:, 1] / M['ma'] + np.mean([m.predict_proba(X)[:, 1] for m in M['C']], 0) / M['mc']
top = np.argsort(-p.reshape(-1, 100), axis=1, kind='stable')[:, :40]; res = y.reshape(-1, 100).argmax(1); K = k[::100]
H = (top == res[:, None]).any(1)
print('## 1. Live SUPREME-40 on sets it never saw\n\n| Set | rounds | hits | rate | z vs 40% |\n|---|---|---|---|---|')
for s in (27, 28, 29, 'all', '27+28'):
    h = H if s == 'all' else H[K != 29] if s == '27+28' else H[K == s]; n = len(h)
    print(f'| {s} | {n} | {h.sum()} | {100*h.mean():.2f}% | {(h.sum()-.4*n)/math.sqrt(.24*n):+.2f} |')
n = len(H); s = 1.96 * math.sqrt(H.mean() * (1 - H.mean()) / n); print(f'\nAll: 95% interval {100*(H.mean()-s):.2f}% to {100*(H.mean()+s):.2f}%; 24-set claim 44.72%.')
R = {int(a): (float(b), int(c)) for a, b, c in re.findall(r'\| (\d\d) \| ([\d.]+)% \| \+[\d.]+ \| (\d+) \|', open('holdout_sets/sup40_xray.md').read())}
print('\n## 2. 24-set rate by kind of set (groups from randomness_tests.md notes)\n\n| Group | Sets | rounds | rate |\n|---|---|---|---|')
low = [3, 4, 7, 10, 13, 16, 22, 24]; dg = [2, 9, 11, 14, 17]; ch = [5, 8, 12, 15, 19, 20, 23]
for nm, g in (('low-repeat', low), ('digit preference only', dg), ('chance-like (pass all)', ch), ('rest', sorted(set(R) - set(low + dg + ch)))):
    N = sum(R[i][1] for i in g); print(f"| {nm} | {' '.join(f'{i:02d}' for i in g)} | {N} | {sum(R[i][0]*R[i][1] for i in g)/N:.2f}% |")
pv = lambda z: math.erfc(z / math.sqrt(2)) / 2
print('\n## 3. Correction for many ideas tried on the same prove sets (Sets 13-24)\n')
for m in (11, 15): print(f'- best z +2.31 (A+C team): one-sided p {pv(2.31):.4f}; with {m} ideas tried p = {1-(1-pv(2.31))**m:.3f}')
